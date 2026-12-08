"""
User & Entity Behavior Analytics (UEBA) & Suspicious Access Pattern Detection.
Tracks per-user behavioral baselines and detects anomalous activity & access patterns.
"""
from typing import Dict, Any, List, Optional, Set
import time


SENSITIVE_PATH_PREFIXES = (
    "/api/protected/hr/payroll",
    "/api/protected/finance/",
    "/api/protected/admin/",
)

HIGH_RISK_WRITE_METHODS = {"POST", "PUT", "DELETE", "PATCH"}


def _infer_zone_from_resource(resource: str) -> str:
    if "/admin" in resource:
        return "ADMIN_CORE"
    if "/finance" in resource:
        return "FINANCE_ZONE"
    if "/hr" in resource:
        return "HR_ZONE"
    if "/public" in resource:
        return "DMZ_PUBLIC"
    return "USER_CORPORATE"


def _is_role_expected_for_resource(role: str, resource: str) -> bool:
    role_upper = (role or "UNKNOWN").upper()
    if role_upper == "ADMIN":
        return True
    if "/api/protected/admin" in resource:
        return False
    if "/api/protected/finance" in resource:
        return role_upper == "FINANCE"
    if "/api/protected/hr/payroll" in resource:
        return role_upper == "HR"
    if "/api/protected/hr/directory" in resource:
        return role_upper in ("EMPLOYEE", "HR", "FINANCE")
    return True


def _hour_circular_distance(h1: int, h2: int) -> int:
    diff = abs(h1 - h2)
    return min(diff, 24 - diff)


class BehavioralAnalyzer:
    """
    Maintains per-user/entity baselines and detects behavioral anomalies
    and suspicious access patterns across sliding time windows.
    """

    def __init__(self):
        self.user_baselines: Dict[str, Dict[str, Any]] = {}
        self.access_events_by_user: Dict[str, List[Dict[str, Any]]] = {}
        self.access_events_by_ip: Dict[str, List[Dict[str, Any]]] = {}
        self._recent_triggers: Dict[str, float] = {}  # deduplicate burst alerts within cooldown

    def reset(self) -> None:
        self.user_baselines.clear()
        self.access_events_by_user.clear()
        self.access_events_by_ip.clear()
        self._recent_triggers.clear()

    def _get_or_create_baseline(self, username: str) -> Dict[str, Any]:
        if username not in self.user_baselines:
            self.user_baselines[username] = {
                "known_devices": set(),
                "known_ips": set(),
                "known_countries": set(),
                "hour_counts": {},  # hour (0..23) -> count
                "total_events": 0,
                "resources_accessed": set(),
                "last_trust_score": None,
                "role_escalation_probes": [],  # timestamps
            }
        return self.user_baselines[username]

    def _can_emit(self, key: str, now: float, cooldown_sec: float = 30.0) -> bool:
        last = self._recent_triggers.get(key)
        if last is not None and (now - last) < cooldown_sec:
            return False
        self._recent_triggers[key] = now
        return True

    def record_baseline_observation(
        self,
        username: str,
        device_id: Optional[str] = None,
        source_ip: Optional[str] = None,
        country: Optional[str] = None,
        resource: Optional[str] = None,
        timestamp: Optional[float] = None,
        hour_override: Optional[int] = None,
    ) -> None:
        """Explicitly seed or update a user's normal behavioral baseline."""
        ts = timestamp if timestamp is not None else time.time()
        hour = hour_override if hour_override is not None else time.localtime(ts).tm_hour
        base = self._get_or_create_baseline(username)
        if device_id:
            base["known_devices"].add(device_id)
        if source_ip:
            base["known_ips"].add(source_ip)
        if country:
            base["known_countries"].add(country)
        if resource:
            base["resources_accessed"].add(resource)
        base["hour_counts"][hour] = base["hour_counts"].get(hour, 0) + 1
        base["total_events"] += 1

    def analyze_behavior(
        self,
        username: str,
        role: str = "EMPLOYEE",
        device_id: Optional[str] = None,
        source_ip: str = "10.0.2.45",
        country: Optional[str] = None,
        resource: str = "/",
        trust_score: Optional[float] = None,
        timestamp: Optional[float] = None,
        hour_override: Optional[int] = None,
        update_baseline: bool = True,
    ) -> Dict[str, Any]:
        """
        Analyze an authentication or access event against the user's behavioral baseline.
        Returns detected behavioral findings and computed behavioral risk score (0-100).
        """
        ts = timestamp if timestamp is not None else time.time()
        hour = hour_override if hour_override is not None else time.localtime(ts).tm_hour
        base = self._get_or_create_baseline(username)

        findings: List[Dict[str, Any]] = []
        risk_score = 0.0
        is_sensitive = any(resource.startswith(p) for p in SENSITIVE_PATH_PREFIXES)

        # 1. New / Unrecognized Device Detection
        if device_id:
            is_rogue_name = any(tag in device_id.upper() for tag in ("ROGUE", "UNKNOWN", "UNMANAGED"))
            if base["known_devices"] and device_id not in base["known_devices"]:
                severity = "HIGH" if (is_sensitive or is_rogue_name) else "MEDIUM"
                risk_score += 35.0 if severity == "HIGH" else 20.0
                findings.append({
                    "anomaly_type": "NEW_DEVICE_ANOMALY",
                    "severity": severity,
                    "description": (
                        f"User '{username}' accessed {resource} from previously unseen device '{device_id}' "
                        f"(baseline devices: {sorted(base['known_devices'])})."
                    ),
                    "remediation": "Require device posture re-attestation and step-up MFA before granting access.",
                })
            elif is_rogue_name and is_sensitive:
                risk_score += 35.0
                findings.append({
                    "anomaly_type": "NEW_DEVICE_ANOMALY",
                    "severity": "HIGH",
                    "description": (
                        f"User '{username}' attempted sensitive access ({resource}) from unmanaged device '{device_id}'."
                    ),
                    "remediation": "Block unmanaged endpoint access and require MDM-enrolled workstation.",
                })

        # 2. Off-Hours / Baseline-Deviating Time Access
        if is_sensitive:
            established_hours: Set[int] = set(base["hour_counts"].keys())
            deviates_from_baseline = (
                base["total_events"] >= 3
                and established_hours
                and min(_hour_circular_distance(hour, h) for h in established_hours) >= 5
            )
            explicit_off_hours = hour_override is not None and (hour < 6 or hour >= 23)
            if explicit_off_hours or deviates_from_baseline:
                risk_score += 25.0
                findings.append({
                    "anomaly_type": "OFF_HOURS_SENSITIVE_ACCESS",
                    "severity": "MEDIUM",
                    "description": (
                        f"Sensitive resource '{resource}' accessed by '{username}' at unusual hour "
                        f"({hour:02d}:00) outside established baseline hours {sorted(established_hours)}."
                    ),
                    "remediation": "Flag for SOC review and require Step-Up MFA verification.",
                })

        # 3. Role / Privilege Escalation Anomaly
        if not _is_role_expected_for_resource(role, resource):
            base["role_escalation_probes"] = [
                t for t in base["role_escalation_probes"] if ts - t <= 300
            ]
            base["role_escalation_probes"].append(ts)
            if len(base["role_escalation_probes"]) >= 2:
                risk_score += 35.0
                findings.append({
                    "anomaly_type": "PRIVILEGE_ESCALATION_ANOMALY",
                    "severity": "HIGH",
                    "description": (
                        f"User '{username}' (role '{role}') repeatedly probed out-of-scope privileged "
                        f"resource '{resource}' ({len(base['role_escalation_probes'])} probes in 5m)."
                    ),
                    "remediation": "Restrict session privileges, audit IAM role bindings, and monitor for lateral escalation.",
                })

        # 4. Sudden Trust Score Drop (Session Risk Spike)
        if trust_score is not None and base["last_trust_score"] is not None:
            drop = base["last_trust_score"] - float(trust_score)
            if drop >= 30.0:
                risk_score += 30.0
                findings.append({
                    "anomaly_type": "SESSION_RISK_SPIKE",
                    "severity": "HIGH",
                    "description": (
                        f"Sudden trust score collapse for '{username}': dropped {round(drop, 1)} points "
                        f"({base['last_trust_score']} -> {trust_score})."
                    ),
                    "remediation": "Suspend active high-privilege tokens and force full re-authentication.",
                })

        # 5. Request Velocity Burst (checked using recent user access events)
        user_events = self.access_events_by_user.get(username, [])
        recent_30s = [e for e in user_events if ts - e["timestamp"] <= 30]
        if len(recent_30s) >= 10 and self._can_emit(f"vel:{username}", ts, cooldown_sec=30.0):
            risk_score += 30.0
            findings.append({
                "anomaly_type": "ABNORMAL_REQUEST_VELOCITY",
                "severity": "HIGH",
                "description": (
                    f"Abnormal automated request burst for '{username}' ({len(recent_30s)} requests in 30s from {source_ip})."
                ),
                "remediation": "Apply API rate-limiting and inspect endpoint for automated credential/token abuse.",
            })

        # Update baseline only when event is not severely anomalous
        if update_baseline and risk_score < 35.0:
            if device_id and not any(tag in device_id.upper() for tag in ("ROGUE", "UNKNOWN", "UNMANAGED")):
                base["known_devices"].add(device_id)
            if source_ip:
                base["known_ips"].add(source_ip)
            if country:
                base["known_countries"].add(country)
            if resource:
                base["resources_accessed"].add(resource)
            base["hour_counts"][hour] = base["hour_counts"].get(hour, 0) + 1
            base["total_events"] += 1

        if trust_score is not None:
            base["last_trust_score"] = float(trust_score)

        return {
            "username": username,
            "risk_score": min(100.0, round(risk_score, 1)),
            "anomalies_detected": [f["anomaly_type"] for f in findings],
            "findings": findings,
        }

    def record_access_and_detect_patterns(
        self,
        username: str,
        role: str,
        resource: str,
        decision: str,
        source_ip: str = "10.0.2.45",
        device_id: str = "UNKNOWN",
        action: str = "GET",
        source_zone: str = "USER_CORPORATE",
        target_zone: Optional[str] = None,
        trust_score: Optional[float] = None,
        is_ip_quarantined: bool = False,
        is_device_quarantined: bool = False,
        timestamp: Optional[float] = None,
        hour_override: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Record an access decision event and detect both behavioral anomalies
        and suspicious access patterns.
        """
        ts = timestamp if timestamp is not None else time.time()
        resolved_target_zone = target_zone or _infer_zone_from_resource(resource)

        evt = {
            "timestamp": ts,
            "username": username,
            "role": role,
            "resource": resource,
            "action": action.upper(),
            "decision": decision.upper(),
            "source_ip": source_ip,
            "device_id": device_id,
            "source_zone": source_zone,
            "target_zone": resolved_target_zone,
            "trust_score": trust_score,
        }

        u_hist = self.access_events_by_user.setdefault(username, [])
        u_hist.append(evt)
        self.access_events_by_user[username] = [e for e in u_hist if ts - e["timestamp"] <= 600]

        ip_hist = self.access_events_by_ip.setdefault(source_ip, [])
        ip_hist.append(evt)
        self.access_events_by_ip[source_ip] = [e for e in ip_hist if ts - e["timestamp"] <= 600]

        pattern_findings: List[Dict[str, Any]] = []

        # Pattern A: Quarantine evasion attempt
        if is_ip_quarantined or is_device_quarantined:
            pattern_findings.append({
                "threat_type": "QUARANTINE_EVASION_ATTEMPT",
                "severity": "CRITICAL",
                "description": (
                    f"Blocked access attempt to '{resource}' from actively quarantined "
                    f"{'IP ' + source_ip if is_ip_quarantined else 'device ' + device_id}."
                ),
                "remediation": "Maintain quarantine isolation and alert SecOps for active evasion.",
            })

        # Pattern B: Repeated access denials (authorization probing) within 120s
        recent_user_120 = [e for e in self.access_events_by_user[username] if ts - e["timestamp"] <= 120]
        recent_ip_120 = [e for e in self.access_events_by_ip[source_ip] if ts - e["timestamp"] <= 120]

        denied_user = [e for e in recent_user_120 if e["decision"] in ("DENY", "QUARANTINE")]
        denied_ip = [e for e in recent_ip_120 if e["decision"] in ("DENY", "QUARANTINE")]
        if (len(denied_user) >= 3 or len(denied_ip) >= 3) and self._can_emit(
            f"denials:{username}:{source_ip}", ts, cooldown_sec=20.0
        ):
            count = max(len(denied_user), len(denied_ip))
            pattern_findings.append({
                "threat_type": "REPEATED_ACCESS_DENIALS",
                "severity": "HIGH",
                "description": (
                    f"Repeated authorization denials detected ({count} DENY/QUARANTINE events in 120s) "
                    f"for user '{username}' from {source_ip}."
                ),
                "remediation": "Throttle session, inspect token integrity, and require step-up re-authentication.",
            })

        # Pattern C: Endpoint / Zone Enumeration (Reconnaissance) within 120s
        distinct_endpoints = {e["resource"] for e in recent_user_120 if "/protected/" in e["resource"]}
        distinct_zones = {e["target_zone"] for e in recent_user_120 if e["target_zone"] != "DMZ_PUBLIC"}
        denied_count = len(denied_user)
        if (
            (len(distinct_endpoints) >= 4 or len(distinct_zones) >= 3)
            and denied_count >= 1
            and self._can_emit(f"enum:{username}:{source_ip}", ts, cooldown_sec=20.0)
        ):
            pattern_findings.append({
                "threat_type": "ENDPOINT_ENUMERATION",
                "severity": "HIGH",
                "description": (
                    f"Suspected reconnaissance/endpoint enumeration by '{username}' ({source_ip}): "
                    f"probed {len(distinct_endpoints)} protected endpoints across {len(distinct_zones)} zones "
                    f"({sorted(distinct_zones)}) in 120s."
                ),
                "remediation": "Isolate session, block cross-zone probing, and trigger incident investigation.",
            })

        # Pattern D: Sensitive Data Exfiltration / High-Risk Write Burst within 60s
        recent_user_60 = [e for e in self.access_events_by_user[username] if ts - e["timestamp"] <= 60]
        sensitive_hits = [
            e for e in recent_user_60
            if any(e["resource"].startswith(p) for p in SENSITIVE_PATH_PREFIXES)
        ]
        sensitive_writes = [
            e for e in sensitive_hits if e["action"] in HIGH_RISK_WRITE_METHODS
        ]
        if (len(sensitive_hits) >= 5 or len(sensitive_writes) >= 3) and self._can_emit(
            f"exfil:{username}", ts, cooldown_sec=20.0
        ):
            pattern_findings.append({
                "threat_type": "SENSITIVE_DATA_EXFILTRATION_RISK",
                "severity": "CRITICAL" if len(sensitive_writes) >= 3 else "HIGH",
                "description": (
                    f"Potential data exfiltration or unauthorized transaction burst by '{username}': "
                    f"{len(sensitive_hits)} sensitive accesses ({len(sensitive_writes)} write ops) within 60s."
                ),
                "remediation": "Revoke active session token, enforce DLP audit, and quarantine source host if unverified.",
            })

        # Also run UEBA behavioral analysis on this event
        behavior_res = self.analyze_behavior(
            username=username,
            role=role,
            device_id=device_id,
            source_ip=source_ip,
            resource=resource,
            trust_score=trust_score,
            timestamp=ts,
            hour_override=hour_override,
            update_baseline=(decision.upper() == "ALLOW"),
        )

        return {
            "pattern_findings": pattern_findings,
            "behavioral_result": behavior_res,
        }
