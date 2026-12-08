"""
Policy Decision Point (PDP) / Zero Trust Rule Engine.
Evaluates Attribute-Based Access Control (ABAC) and context before granting access.
"""
import copy
import re
from typing import Dict, Any, List, Optional
from ..config import NETWORK_ZONES, RESOURCE_POLICIES, SYSTEM_PROTECTED_POLICY_IDS

_VALID_POLICY_ID_RE = re.compile(r"^POL-[A-Za-z0-9_-]{2,32}$")
_VALID_EFFECTS = {"ALLOW", "DENY"}
_VALID_ACTIONS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
_VALID_ROLES = {"*", "ADMIN", "FINANCE", "HR", "EMPLOYEE", "GUEST"}
_VALID_SENSITIVITIES = {"PUBLIC", "INTERNAL", "RESTRICTED", "CONFIDENTIAL", "CRITICAL", "TOP_SECRET"}

class PolicyValidationError(ValueError):
    """Raised when a policy payload fails validation."""

class PolicyConflictError(ValueError):
    """Raised when a policy operation conflicts with an existing ID or rule."""

class ProtectedPolicyError(PermissionError):
    """Raised when attempting to weaken or delete a mandatory system policy."""

_SEVERE_ANOMALY_MARKERS = (
    "LATERAL_MOVEMENT",
    "BRUTE_FORCE",
    "MALWARE",
    "POSTURE_TAMPER",
    "DEVICE_QUARANTINED",
    "IP_QUARANTINED",
)


def _normalize_resource_path(resource_path: str) -> str:
    """Normalize a resource URI path while keeping root '/' intact."""
    if not isinstance(resource_path, str):
        return ""
    stripped = resource_path.strip().split("?", 1)[0]
    if not stripped:
        return ""
    if stripped == "/":
        return "/"
    return stripped.rstrip("/")


class PolicyDecisionPoint:
    def __init__(self, custom_policies: Optional[List[Dict[str, Any]]] = None):
        self.policies = (
            copy.deepcopy(custom_policies)
            if custom_policies is not None
            else copy.deepcopy(RESOURCE_POLICIES)
        )

    def get_policy_for_resource(self, resource_path: str) -> Optional[Dict[str, Any]]:
        target = _normalize_resource_path(resource_path)
        if not target:
            return None

        exact_matches: List[Dict[str, Any]] = []
        prefix_matches: List[tuple[int, Dict[str, Any]]] = []

        for pol in self.policies:
            pol_res = _normalize_resource_path(pol.get("resource", ""))
            if not pol_res:
                continue

            if pol_res == target:
                exact_matches.append(pol)
                continue

            if pol_res.endswith("/*"):
                prefix = pol_res[:-2] or "/"
            elif pol.get("allow_prefix"):
                prefix = pol_res
            else:
                continue

            if prefix == "/":
                matches = target.startswith("/")
            else:
                matches = target == prefix or target.startswith(prefix + "/")

            if matches:
                prefix_matches.append((len(prefix), pol))

        # Explicit DENY policies always take precedence over ALLOW regardless of ordering
        for pol in exact_matches:
            if str(pol.get("effect", "ALLOW")).strip().upper() == "DENY":
                return pol
        for _, pol in sorted(prefix_matches, key=lambda item: item[0], reverse=True):
            if str(pol.get("effect", "ALLOW")).strip().upper() == "DENY":
                return pol

        if exact_matches:
            return exact_matches[0]
        if prefix_matches:
            prefix_matches.sort(key=lambda item: item[0], reverse=True)
            return prefix_matches[0][1]
        return None

    def evaluate(
        self,
        username: str,
        role: str,
        mfa_verified: bool,
        trust_score: float,
        is_device_compliant: bool,
        resource_path: str,
        action: Optional[str] = None,
        source_zone: str = "USER_CORPORATE",
        anomalies: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        normalized_anomalies = [str(a).upper() for a in (anomalies or [])]
        normalized_action = (action.strip().upper() if isinstance(action, str) else "") if action is not None else ""
        policy = self.get_policy_for_resource(resource_path)

        # 0. Default-Deny when no explicit policy rule matches
        if not policy:
            return {
                "decision": "DENY",
                "policy_id": "DEFAULT_DENY_FALLBACK",
                "reason": f"Zero Trust Default Deny: No explicit policy rule for resource {resource_path}",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": 100
            }

        policy_id = policy.get("id", "UNNAMED_POLICY")
        min_trust = float(policy.get("min_trust", 100))

        # 1. Explicit Deny Rule
        if str(policy.get("effect", "ALLOW")).strip().upper() == "DENY":
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": f"Explicit Policy Deny: Access to {resource_path} is prohibited by {policy_id}",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 2. Check for Active Severe Threat / Quarantined state
        if any(marker in anomaly for anomaly in normalized_anomalies for marker in _SEVERE_ANOMALY_MARKERS):
            return {
                "decision": "QUARANTINE",
                "policy_id": policy_id,
                "reason": "Active cyber threat or endpoint tampering detected. Host/session quarantined.",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 3. Check Impossible Travel Anomaly
        if any("IMPOSSIBLE_TRAVEL" in anomaly for anomaly in normalized_anomalies):
            if not mfa_verified and trust_score >= 50:
                return {
                    "decision": "STEP_UP_MFA",
                    "policy_id": policy_id,
                    "reason": "Impossible travel geo-velocity anomaly detected. Step-Up MFA required.",
                    "resource": resource_path,
                    "action": normalized_action,
                    "trust_score": trust_score,
                    "min_trust_required": min_trust
                }
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": "Impossible travel geo-velocity anomaly detected. Access denied.",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 4. Check Requested Action
        allowed_actions = [str(a).strip().upper() for a in policy.get("allowed_actions", ["GET", "POST"])]
        if action is None:
            # Backward-compatibility for legacy internal callers omitting `action`:
            # infer only when matched to an exact policy with a single unambiguous allowed action.
            is_exact_match = _normalize_resource_path(policy.get("resource", "")) == _normalize_resource_path(resource_path)
            if is_exact_match and len(allowed_actions) == 1:
                normalized_action = allowed_actions[0]
            else:
                return {
                    "decision": "DENY",
                    "policy_id": policy_id,
                    "reason": f"Action Required: Explicit HTTP action must be specified for {resource_path}",
                    "resource": resource_path,
                    "action": "",
                    "trust_score": trust_score,
                    "min_trust_required": min_trust
                }
        elif not normalized_action or normalized_action not in allowed_actions:
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": f"Action Unauthorized: '{normalized_action or 'NONE'}' is not permitted on {resource_path} (allowed: {allowed_actions})",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 5. Check Source Network Zone
        if not source_zone or source_zone not in NETWORK_ZONES:
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": f"Source Zone Unauthorized: Unrecognized network zone '{source_zone}'",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        target_zone = policy.get("zone", "DMZ_PUBLIC")
        if "allowed_source_zones" in policy:
            allowed_source_zones = list(policy["allowed_source_zones"])
        elif target_zone == "DMZ_PUBLIC":
            allowed_source_zones = list(NETWORK_ZONES.keys())
        else:
            allowed_source_zones = [z for z in NETWORK_ZONES.keys() if z != "DMZ_PUBLIC"]

        if source_zone not in allowed_source_zones:
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": f"Source Zone Unauthorized: Traffic from '{source_zone}' cannot access '{target_zone}'",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 6. Check Device Posture Compliance
        if policy.get("require_compliant_device", True) and not is_device_compliant:
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": "Device Posture Non-Compliant: Endpoint failed security health checks (EDR, encryption or OS patch)",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 7. Check Role Authorization (No implicit ADMIN bypass)
        required_roles = policy.get("required_roles", [])
        if "*" not in required_roles and role not in required_roles:
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": f"Role Unauthorized: User role '{role}' is not in required roles {required_roles}",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 8. Check MFA Requirement
        if policy.get("require_mfa", False) and not mfa_verified:
            if trust_score >= 50:
                return {
                    "decision": "STEP_UP_MFA",
                    "policy_id": policy_id,
                    "reason": f"Step-Up Authentication Required: Accessing {policy.get('sensitivity', 'PROTECTED')} resource requires MFA verification",
                    "resource": resource_path,
                    "action": normalized_action,
                    "trust_score": trust_score,
                    "min_trust_required": min_trust
                }
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": "MFA required and trust score is too low to step-up",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 9. Check Dynamic Continuous Trust Score
        if trust_score < min_trust:
            if min_trust - trust_score <= 15 and not mfa_verified:
                return {
                    "decision": "STEP_UP_MFA",
                    "policy_id": policy_id,
                    "reason": f"Trust Score ({trust_score}) decayed below required threshold ({min_trust}). Step-Up MFA required to re-elevate trust.",
                    "resource": resource_path,
                    "action": normalized_action,
                    "trust_score": trust_score,
                    "min_trust_required": min_trust
                }
            return {
                "decision": "DENY",
                "policy_id": policy_id,
                "reason": f"Trust Score Insufficient: Current trust ({trust_score}) < Required minimum ({min_trust})",
                "resource": resource_path,
                "action": normalized_action,
                "trust_score": trust_score,
                "min_trust_required": min_trust
            }

        # 10. All Zero Trust checks satisfied
        return {
            "decision": "ALLOW",
            "policy_id": policy_id,
            "reason": f"Access Granted: User '{username}', device compliant, trust score ({trust_score}) >= {min_trust}",
            "resource": resource_path,
            "action": normalized_action,
            "source_zone": source_zone,
            "target_zone": target_zone,
            "trust_score": trust_score,
            "min_trust_required": min_trust,
            "sensitivity": policy.get("sensitivity", "INTERNAL")
        }

    def list_policies(self) -> List[Dict[str, Any]]:
        return copy.deepcopy(self.policies)

    @staticmethod
    def _validate_normalized_policy(policy_data: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(policy_data, dict):
            raise PolicyValidationError("Policy payload must be a JSON object")

        allowed_keys = {
            "id",
            "resource",
            "zone",
            "effect",
            "allowed_actions",
            "allowed_source_zones",
            "min_trust",
            "required_roles",
            "require_mfa",
            "require_compliant_device",
            "sensitivity",
            "description",
            "allow_prefix",
            "protected",
        }
        unknown_keys = set(policy_data.keys()) - allowed_keys
        if unknown_keys:
            raise PolicyValidationError(f"Unsupported policy fields: {sorted(unknown_keys)}")

        pol_id = policy_data.get("id")
        if not isinstance(pol_id, str) or not _VALID_POLICY_ID_RE.fullmatch(pol_id.strip()):
            raise PolicyValidationError("Policy id must match pattern 'POL-<2..32 chars>'")
        pol_id = pol_id.strip()

        raw_resource = policy_data.get("resource")
        if not isinstance(raw_resource, str) or any(ch.isspace() for ch in raw_resource):
            raise PolicyValidationError("Policy resource must be a non-empty URI string without whitespace")
        if "?" in raw_resource or "#" in raw_resource or ".." in raw_resource:
            raise PolicyValidationError("Policy resource contains forbidden characters or path traversal")
        resource = _normalize_resource_path(raw_resource)
        if (
            not (resource.startswith("/api/") or resource == "/ws/telemetry")
            or resource in ("/api", "/api/*")
        ):
            raise PolicyValidationError(
                "Policy resource must start with '/api/' (or '/ws/telemetry') and specify a concrete path"
            )
        if "*" in resource and not resource.endswith("/*"):
            raise PolicyValidationError("Wildcard '*' is only supported as a trailing '/*' segment")

        zone = policy_data.get("zone")
        if not isinstance(zone, str) or zone not in NETWORK_ZONES:
            raise PolicyValidationError(f"Invalid target zone '{zone}'")

        effect = str(policy_data.get("effect", "ALLOW")).strip().upper()
        if effect not in _VALID_EFFECTS:
            raise PolicyValidationError(f"Invalid policy effect '{effect}'; expected ALLOW or DENY")

        raw_actions = policy_data.get("allowed_actions")
        if not isinstance(raw_actions, list) or not raw_actions:
            raise PolicyValidationError("allowed_actions must be a non-empty list of HTTP methods")
        allowed_actions: List[str] = []
        for act in raw_actions:
            if not isinstance(act, str) or act.strip().upper() not in _VALID_ACTIONS:
                raise PolicyValidationError(f"Unsupported HTTP action '{act}'")
            norm_act = act.strip().upper()
            if norm_act not in allowed_actions:
                allowed_actions.append(norm_act)

        raw_source_zones = policy_data.get("allowed_source_zones")
        if raw_source_zones is not None:
            if not isinstance(raw_source_zones, list) or not raw_source_zones:
                raise PolicyValidationError("allowed_source_zones must be a non-empty list of valid zones")
            allowed_source_zones: List[str] = []
            for src_z in raw_source_zones:
                if not isinstance(src_z, str) or src_z not in NETWORK_ZONES:
                    raise PolicyValidationError(f"Invalid allowed_source_zones entry '{src_z}'")
                if src_z not in allowed_source_zones:
                    allowed_source_zones.append(src_z)
        elif zone == "DMZ_PUBLIC":
            allowed_source_zones = list(NETWORK_ZONES.keys())
        else:
            allowed_source_zones = [z for z in NETWORK_ZONES.keys() if z != "DMZ_PUBLIC"]

        raw_trust = policy_data.get("min_trust")
        if isinstance(raw_trust, bool) or not isinstance(raw_trust, (int, float)):
            raise PolicyValidationError("min_trust must be a numeric value between 0 and 100")
        min_trust = float(raw_trust)
        if min_trust < 0.0 or min_trust > 100.0:
            raise PolicyValidationError("min_trust must be between 0 and 100")

        raw_roles = policy_data.get("required_roles")
        if not isinstance(raw_roles, list) or not raw_roles:
            raise PolicyValidationError("required_roles must be a non-empty list")
        required_roles: List[str] = []
        for r in raw_roles:
            if not isinstance(r, str) or r.strip() not in _VALID_ROLES:
                raise PolicyValidationError(f"Unsupported role '{r}' in required_roles")
            norm_role = r.strip()
            if norm_role not in required_roles:
                required_roles.append(norm_role)

        if effect == "ALLOW" and "*" in required_roles and zone != "DMZ_PUBLIC":
            raise PolicyValidationError("Wildcard '*' role is not permitted on internal ALLOW policies")

        require_mfa = policy_data.get("require_mfa")
        require_compliant_device = policy_data.get("require_compliant_device")
        if not isinstance(require_mfa, bool) or not isinstance(require_compliant_device, bool):
            raise PolicyValidationError("require_mfa and require_compliant_device must be booleans")

        sensitivity = str(policy_data.get("sensitivity", "CONFIDENTIAL")).strip().upper()
        if sensitivity not in _VALID_SENSITIVITIES:
            raise PolicyValidationError(f"Invalid sensitivity '{sensitivity}'")

        description = policy_data.get("description", "")
        if not isinstance(description, str):
            raise PolicyValidationError("description must be a string")

        allow_prefix = bool(policy_data.get("allow_prefix", False)) or resource.endswith("/*")

        return {
            "id": pol_id,
            "resource": resource,
            "zone": zone,
            "effect": effect,
            "allowed_actions": allowed_actions,
            "allowed_source_zones": allowed_source_zones,
            "min_trust": min_trust,
            "required_roles": required_roles,
            "require_mfa": require_mfa,
            "require_compliant_device": require_compliant_device,
            "sensitivity": sensitivity,
            "protected": bool(policy_data.get("protected", False)),
            "allow_prefix": allow_prefix,
            "description": description.strip(),
        }

    def get_policy_by_id(self, policy_id: str) -> Optional[Dict[str, Any]]:
        for pol in self.policies:
            if pol.get("id") == policy_id:
                return copy.deepcopy(pol)
        return None

    def create_policy(self, policy_data: Dict[str, Any]) -> Dict[str, Any]:
        normalized = self._validate_normalized_policy(policy_data)
        normalized["protected"] = False  # Custom API-created policies cannot claim system protection

        if any(pol.get("id") == normalized["id"] for pol in self.policies):
            raise PolicyConflictError(f"Policy ID '{normalized['id']}' already exists")

        # Prevent creating a permissive ALLOW rule that collides with a mandatory system resource
        for existing in self.policies:
            if (
                _normalize_resource_path(existing.get("resource", "")) == normalized["resource"]
                and str(existing.get("effect", "ALLOW")).upper() == normalized["effect"]
            ):
                if existing.get("protected") or existing.get("id") in SYSTEM_PROTECTED_POLICY_IDS:
                    raise ProtectedPolicyError(
                        f"Cannot create duplicate rule for protected resource '{normalized['resource']}'"
                    )
                raise PolicyConflictError(
                    f"A {normalized['effect']} policy already exists for resource '{normalized['resource']}'"
                )

        self.policies.append(normalized)
        return copy.deepcopy(normalized)

    def add_policy(self, policy_data: Dict[str, Any]):
        if any(pol.get("id") == policy_data.get("id") for pol in self.policies):
            raise PolicyConflictError(f"Policy ID '{policy_data.get('id')}' already exists")
        self.policies.append(copy.deepcopy(policy_data))

    def update_policy(self, policy_id: str, updated_data: Dict[str, Any], *, strict: bool = False) -> bool:
        for idx, pol in enumerate(self.policies):
            if pol.get("id") == policy_id:
                if not strict:
                    self.policies[idx].update(copy.deepcopy(updated_data))
                    return True

                if "id" in updated_data and updated_data["id"] != policy_id:
                    raise PolicyValidationError("Policy ID in body must match target policy_id")

                merged = copy.deepcopy(pol)
                merged.update(updated_data)
                merged["id"] = policy_id
                validated = self._validate_normalized_policy(merged)

                is_protected = bool(pol.get("protected")) or policy_id in SYSTEM_PROTECTED_POLICY_IDS
                if is_protected:
                    validated["protected"] = True
                    if validated["resource"] != _normalize_resource_path(pol.get("resource", "")):
                        raise ProtectedPolicyError(f"Cannot alter resource path of protected policy '{policy_id}'")
                    if validated["zone"] != pol.get("zone"):
                        raise ProtectedPolicyError(f"Cannot alter zone of protected policy '{policy_id}'")
                    if validated["effect"] != str(pol.get("effect", "ALLOW")).upper():
                        raise ProtectedPolicyError(f"Cannot alter effect of protected policy '{policy_id}'")
                    if validated["min_trust"] < float(pol.get("min_trust", 0)):
                        raise ProtectedPolicyError(f"Cannot lower min_trust of protected policy '{policy_id}'")
                    if pol.get("require_mfa") and not validated["require_mfa"]:
                        raise ProtectedPolicyError(f"Cannot disable require_mfa on protected policy '{policy_id}'")
                    if pol.get("require_compliant_device") and not validated["require_compliant_device"]:
                        raise ProtectedPolicyError(
                            f"Cannot disable require_compliant_device on protected policy '{policy_id}'"
                        )
                    if not set(validated["required_roles"]).issubset(set(pol.get("required_roles", []))):
                        raise ProtectedPolicyError(f"Cannot widen required_roles on protected policy '{policy_id}'")
                    if not set(validated["allowed_actions"]).issubset(set(pol.get("allowed_actions", []))):
                        raise ProtectedPolicyError(f"Cannot widen allowed_actions on protected policy '{policy_id}'")
                    if not set(validated["allowed_source_zones"]).issubset(
                        set(pol.get("allowed_source_zones", []))
                    ):
                        raise ProtectedPolicyError(
                            f"Cannot widen allowed_source_zones on protected policy '{policy_id}'"
                        )

                self.policies[idx] = validated
                return True
        return False

    def delete_policy(self, policy_id: str) -> bool:
        for idx, pol in enumerate(self.policies):
            if pol.get("id") == policy_id:
                if pol.get("protected") or policy_id in SYSTEM_PROTECTED_POLICY_IDS:
                    raise ProtectedPolicyError(f"Mandatory system policy '{policy_id}' cannot be deleted")
                self.policies.pop(idx)
                return True
        return False
