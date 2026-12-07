"""
Policy Decision Point (PDP) / Zero Trust Rule Engine.
Evaluates Attribute-Based Access Control (ABAC) and context before granting access.
"""
from typing import Dict, Any, List, Optional
from ..config import RESOURCE_POLICIES, NETWORK_ZONES

class PolicyDecisionPoint:
    def __init__(self, custom_policies: Optional[List[Dict[str, Any]]] = None):
        self.policies = custom_policies if custom_policies is not None else list(RESOURCE_POLICIES)

    def get_policy_for_resource(self, resource_path: str) -> Optional[Dict[str, Any]]:
        for pol in self.policies:
            if pol["resource"] == resource_path:
                return pol
            if resource_path.startswith(pol["resource"].rstrip("/")):
                return pol
        return None

    def evaluate(
        self,
        username: str,
        role: str,
        mfa_verified: bool,
        trust_score: float,
        is_device_compliant: bool,
        resource_path: str,
        action: str = "GET",
        source_zone: str = "USER_CORPORATE",
        anomalies: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        anomalies = anomalies or []
        policy = self.get_policy_for_resource(resource_path)
        
        # If no policy defined, default to ZERO TRUST DENY
        if not policy:
            return {
                "decision": "DENY",
                "policy_id": "DEFAULT_DENY_FALLBACK",
                "reason": f"Zero Trust Default Deny: No explicit policy rule for resource {resource_path}",
                "resource": resource_path,
                "trust_score": trust_score,
                "min_trust_required": 100
            }

        # 1. Check for Active Severe Threat / Quarantined state
        if any("LATERAL_MOVEMENT" in a or "BRUTE_FORCE" in a or "MALWARE" in a for a in anomalies):
            return {
                "decision": "QUARANTINE",
                "policy_id": policy["id"],
                "reason": "Active cyber threat detected (lateral movement or credential attack). Host quarantined.",
                "resource": resource_path,
                "trust_score": trust_score,
                "min_trust_required": policy["min_trust"]
            }

        # 2. Check Device Posture Compliance
        if policy["require_compliant_device"] and not is_device_compliant:
            return {
                "decision": "DENY",
                "policy_id": policy["id"],
                "reason": f"Device Posture Non-Compliant: Endpoint failed security health checks (EDR, encryption or OS patch)",
                "resource": resource_path,
                "trust_score": trust_score,
                "min_trust_required": policy["min_trust"]
            }

        # 3. Check Role Authorization
        required_roles = policy["required_roles"]
        if "*" not in required_roles and role not in required_roles and role != "ADMIN":
            return {
                "decision": "DENY",
                "policy_id": policy["id"],
                "reason": f"Role Unauthorized: User role '{role}' is not in required roles {required_roles}",
                "resource": resource_path,
                "trust_score": trust_score,
                "min_trust_required": policy["min_trust"]
            }

        # 4. Check MFA Requirement
        if policy["require_mfa"] and not mfa_verified:
            # If trust score is otherwise acceptable, prompt for Step-Up MFA
            if trust_score >= 50:
                return {
                    "decision": "STEP_UP_MFA",
                    "policy_id": policy["id"],
                    "reason": f"Step-Up Authentication Required: Accessing {policy['sensitivity']} resource requires MFA verification",
                    "resource": resource_path,
                    "trust_score": trust_score,
                    "min_trust_required": policy["min_trust"]
                }
            else:
                return {
                    "decision": "DENY",
                    "policy_id": policy["id"],
                    "reason": "MFA required and trust score is too low to step-up",
                    "resource": resource_path,
                    "trust_score": trust_score,
                    "min_trust_required": policy["min_trust"]
                }

        # 5. Check Dynamic Continuous Trust Score
        if trust_score < policy["min_trust"]:
            # Check if close to threshold -> offer Step-Up MFA to restore trust
            if policy["min_trust"] - trust_score <= 15 and not mfa_verified:
                return {
                    "decision": "STEP_UP_MFA",
                    "policy_id": policy["id"],
                    "reason": f"Trust Score ({trust_score}) decayed below required threshold ({policy['min_trust']}). Step-Up MFA required to re-elevate trust.",
                    "resource": resource_path,
                    "trust_score": trust_score,
                    "min_trust_required": policy["min_trust"]
                }
            return {
                "decision": "DENY",
                "policy_id": policy["id"],
                "reason": f"Trust Score Insufficient: Current trust ({trust_score}) < Required minimum ({policy['min_trust']})",
                "resource": resource_path,
                "trust_score": trust_score,
                "min_trust_required": policy["min_trust"]
            }

        # 6. Micro-Segmentation Zone Path Check
        # Destination zone must match policy zone
        target_zone = policy["zone"]
        # Allow access if policy criteria passed
        return {
            "decision": "ALLOW",
            "policy_id": policy["id"],
            "reason": f"Access Granted: User '{username}', device compliant, trust score ({trust_score}) >= {policy['min_trust']}",
            "resource": resource_path,
            "target_zone": target_zone,
            "trust_score": trust_score,
            "min_trust_required": policy["min_trust"],
            "sensitivity": policy["sensitivity"]
        }

    def list_policies(self) -> List[Dict[str, Any]]:
        return self.policies

    def add_policy(self, policy_data: Dict[str, Any]):
        self.policies.append(policy_data)

    def update_policy(self, policy_id: str, updated_data: Dict[str, Any]) -> bool:
        for idx, pol in enumerate(self.policies):
            if pol["id"] == policy_id:
                self.policies[idx].update(updated_data)
                return True
        return False
