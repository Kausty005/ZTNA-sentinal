"""
Alert Correlation, Kill-Chain Detection, Severity Classification, and Incident History Manager.
"""
from typing import Dict, Any, List, Optional, Tuple
import time


SEVERITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
RANK_TO_SEVERITY = {1: "LOW", 2: "MEDIUM", 3: "HIGH", 4: "CRITICAL"}

BASE_THREAT_RISK: Dict[str, float] = {
    "BRUTE_FORCE_ATTACK": 82.0,
    "DISTRIBUTED_BRUTE_FORCE": 88.0,
    "PASSWORD_SPRAYING_ATTACK": 84.0,
    "SUSPICIOUS_LOGIN_AFTER_BRUTE_FORCE": 90.0,
    "IMPOSSIBLE_TRAVEL_ANOMALY": 74.0,
    "UNAUTHORIZED_LATERAL_MOVEMENT": 88.0,
    "ENDPOINT_POSTURE_DEGRADATION": 76.0,
    "NEW_DEVICE_ANOMALY": 60.0,
    "OFF_HOURS_SENSITIVE_ACCESS": 52.0,
    "PRIVILEGE_ESCALATION_ANOMALY": 75.0,
    "ABNORMAL_REQUEST_VELOCITY": 66.0,
    "SESSION_RISK_SPIKE": 68.0,
    "REPEATED_ACCESS_DENIALS": 65.0,
    "ENDPOINT_ENUMERATION": 72.0,
    "SENSITIVE_DATA_EXFILTRATION_RISK": 86.0,
    "QUARANTINE_EVASION_ATTEMPT": 92.0,
}

ZONE_RISK_BOOST: Dict[str, float] = {
    "ADMIN_CORE": 12.0,
    "FINANCE_ZONE": 10.0,
    "HR_ZONE": 6.0,
    "USER_CORPORATE": 2.0,
    "DMZ_PUBLIC": 0.0,
}


def risk_score_to_severity(risk_score: float) -> str:
    if risk_score >= 85.0:
        return "CRITICAL"
    if risk_score >= 65.0:
        return "HIGH"
    if risk_score >= 40.0:
        return "MEDIUM"
    return "LOW"


def classify_severity(
    threat_type: str,
    target_zone: Optional[str] = None,
    resource: Optional[str] = None,
    repeat_count: int = 1,
    risk_boost: float = 0.0,
    requested_severity: Optional[str] = None,
) -> Tuple[str, float]:
    """
    Compute standardized risk_score (0-100) and severity classification
    (LOW, MEDIUM, HIGH, CRITICAL) from threat category, target sensitivity, and repetition.
    """
    base = BASE_THREAT_RISK.get(threat_type, 55.0)
    zone = target_zone
    if not zone and resource:
        if "/admin" in resource:
            zone = "ADMIN_CORE"
        elif "/finance" in resource:
            zone = "FINANCE_ZONE"
        elif "/hr" in resource:
            zone = "HR_ZONE"

    zone_boost = ZONE_RISK_BOOST.get(zone or "", 0.0)
    repeat_boost = min(15.0, max(0, repeat_count - 1) * 5.0)
    risk_score = min(100.0, round(base + zone_boost + repeat_boost + risk_boost, 1))
    computed_sev = risk_score_to_severity(risk_score)

    if requested_severity and requested_severity in SEVERITY_RANK:
        if SEVERITY_RANK[requested_severity] > SEVERITY_RANK[computed_sev]:
            computed_sev = requested_severity
            # Align score floor with explicit higher severity
            floors = {"LOW": 25.0, "MEDIUM": 45.0, "HIGH": 70.0, "CRITICAL": 88.0}
            risk_score = max(risk_score, floors[computed_sev])

    return computed_sev, round(risk_score, 1)


def _detect_attack_chain(threat_types: List[str]) -> Optional[Tuple[str, str, str]]:
    """
    Match correlated threat types to multi-stage kill-chain patterns.
    Returns (chain_name, kill_chain_stage, recommended_action) if matched.
    """
    tset = set(threat_types)

    has_cred = bool(tset & {
        "BRUTE_FORCE_ATTACK",
        "DISTRIBUTED_BRUTE_FORCE",
        "PASSWORD_SPRAYING_ATTACK",
        "SUSPICIOUS_LOGIN_AFTER_BRUTE_FORCE",
        "IMPOSSIBLE_TRAVEL_ANOMALY",
    })
    has_lateral = "UNAUTHORIZED_LATERAL_MOVEMENT" in tset
    has_recon = bool(tset & {"ENDPOINT_ENUMERATION", "REPEATED_ACCESS_DENIALS", "PRIVILEGE_ESCALATION_ANOMALY"})
    has_posture = "ENDPOINT_POSTURE_DEGRADATION" in tset
    has_exfil = "SENSITIVE_DATA_EXFILTRATION_RISK" in tset
    has_ueba = bool(tset & {"NEW_DEVICE_ANOMALY", "OFF_HOURS_SENSITIVE_ACCESS", "SESSION_RISK_SPIKE", "ABNORMAL_REQUEST_VELOCITY"})

    if has_cred and has_lateral:
        return (
            "CREDENTIAL_COMPROMISE_TO_LATERAL_MOVEMENT",
            "Credential Access -> Lateral Movement",
            "Quarantine source IP and endpoint immediately, revoke all user sessions, and force password + MFA reset.",
        )
    if has_posture and (has_lateral or has_recon or has_exfil):
        return (
            "ENDPOINT_COMPROMISE_CHAIN",
            "Defense Evasion -> Privilege/Lateral Escalation",
            "Isolate compromised device via MDM/nftables, revoke session tokens, and perform forensic triage.",
        )
    if "IMPOSSIBLE_TRAVEL_ANOMALY" in tset and (has_ueba or has_exfil or has_recon):
        return (
            "ACCOUNT_TAKEOVER_CHAIN",
            "Initial Access (Geo-Anomaly) -> Suspicious Post-Auth Activity",
            "Enforce Step-Up MFA, revoke untrusted session, and audit recent resource access.",
        )
    if "ENDPOINT_ENUMERATION" in tset and "REPEATED_ACCESS_DENIALS" in tset:
        return (
            "RECON_AND_PROBING_CAMPAIGN",
            "Discovery & Authorization Probing",
            "Rate-limit and quarantine probing source, audit target zone allowlists.",
        )
    if len(tset) >= 3:
        return (
            "MULTI_VECTOR_THREAT",
            "Multi-Stage Correlated Intrusion",
            "Escalate to Tier-2 SecOps incident response and contain involved entities.",
        )
    return None


class IncidentManager:
    """
    Correlates related SIEM alerts into unified security incidents,
    tracks kill-chain escalation, and maintains full incident history.
    """

    def __init__(self, correlation_window_sec: int = 300, max_incidents: int = 500):
        self.correlation_window_sec = correlation_window_sec
        self.max_incidents = max_incidents
        self.incidents: Dict[str, Dict[str, Any]] = {}
        self.incident_order: List[str] = []  # newest first
        self._seq = 0

    def reset(self) -> None:
        self.incidents.clear()
        self.incident_order.clear()
        self._seq = 0

    def _next_id(self) -> str:
        self._seq += 1
        return f"INC-{self._seq:04d}"

    @staticmethod
    def _is_real_entity(value: Optional[str], ignore_values: Tuple[str, ...]) -> bool:
        return bool(value) and value not in ignore_values

    def _find_correlatable_incident(self, alert: Dict[str, Any], now: float) -> Optional[Dict[str, Any]]:
        username = alert.get("username")
        source_ip = alert.get("source_ip")
        device_id = alert.get("device_id")

        valid_user = self._is_real_entity(username, ("unknown", "anonymous", "attacker_probe"))
        valid_ip = self._is_real_entity(source_ip, ("Client-Agent", "127.0.0.1", "unknown"))
        valid_dev = self._is_real_entity(device_id, ("UNKNOWN", "DEV-UNKNOWN", "unknown"))

        for inc_id in self.incident_order:
            inc = self.incidents[inc_id]
            if inc["status"] == "RESOLVED":
                continue
            if (now - inc["updated_at"]) > self.correlation_window_sec:
                continue

            if valid_user and username in inc["affected_users"]:
                return inc
            if valid_ip and source_ip in inc["source_ips"]:
                return inc
            if valid_dev and device_id in inc["affected_devices"]:
                return inc
        return None

    def correlate_alert(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        """
        Correlate an incoming alert with existing open/active incidents or create a new incident.
        Updates alert['incident_id'] and returns the correlated incident.
        """
        now = float(alert.get("timestamp") or time.time())
        threat_type = alert["threat_type"]
        username = alert.get("username")
        source_ip = alert.get("source_ip")
        device_id = alert.get("device_id")
        target_zone = alert.get("target_zone")
        alert_sev = alert.get("severity", "MEDIUM")
        alert_risk = float(alert.get("risk_score", 50.0))

        inc = self._find_correlatable_incident(alert, now)
        if inc is None:
            inc_id = self._next_id()
            users = [username] if username else []
            ips = [source_ip] if source_ip and source_ip != "Client-Agent" else []
            devices = [device_id] if device_id and device_id != "UNKNOWN" else []
            zones = [target_zone] if target_zone else []

            inc = {
                "incident_id": inc_id,
                "title": f"{threat_type.replace('_', ' ').title()} ({username or source_ip})",
                "category": threat_type,
                "attack_pattern": None,
                "kill_chain_stage": "Single-Vector Detection",
                "severity": alert_sev,
                "risk_score": alert_risk,
                "status": "CONTAINED" if alert.get("auto_contained") else "OPEN",
                "created_at": now,
                "updated_at": now,
                "resolved_at": None,
                "affected_users": users,
                "source_ips": ips,
                "affected_devices": devices,
                "target_zones": zones,
                "threat_types": [threat_type],
                "alert_ids": [alert["id"]],
                "alert_count": 1,
                "correlated": False,
                "confidence_score": 0.75,
                "remediation_actions": [alert["remediation"]] if alert.get("remediation") else [],
                "resolution_notes": "",
                "timeline": [
                    {
                        "timestamp": now,
                        "event": threat_type,
                        "alert_id": alert["id"],
                        "severity": alert_sev,
                        "summary": alert["description"],
                    }
                ],
            }
            self.incidents[inc_id] = inc
            self.incident_order.insert(0, inc_id)
            if len(self.incident_order) > self.max_incidents:
                oldest_id = self.incident_order.pop()
                self.incidents.pop(oldest_id, None)
        else:
            # Merge into existing incident & evaluate kill-chain escalation
            inc["updated_at"] = now
            inc["alert_ids"].append(alert["id"])
            inc["alert_count"] = len(inc["alert_ids"])
            inc["correlated"] = inc["alert_count"] > 1

            if username and username not in inc["affected_users"]:
                inc["affected_users"].append(username)
            if source_ip and source_ip != "Client-Agent" and source_ip not in inc["source_ips"]:
                inc["source_ips"].append(source_ip)
            if device_id and device_id != "UNKNOWN" and device_id not in inc["affected_devices"]:
                inc["affected_devices"].append(device_id)
            if target_zone and target_zone not in inc["target_zones"]:
                inc["target_zones"].append(target_zone)
            if threat_type not in inc["threat_types"]:
                inc["threat_types"].append(threat_type)
            if alert.get("remediation") and alert["remediation"] not in inc["remediation_actions"]:
                inc["remediation_actions"].append(alert["remediation"])

            inc["timeline"].append({
                "timestamp": now,
                "event": threat_type,
                "alert_id": alert["id"],
                "severity": alert_sev,
                "summary": alert["description"],
            })

            # Escalate severity & risk score on correlation
            chain = _detect_attack_chain(inc["threat_types"])
            if chain:
                pattern_name, stage, rec_action = chain
                inc["attack_pattern"] = pattern_name
                inc["kill_chain_stage"] = stage
                inc["title"] = f"Correlated {pattern_name.replace('_', ' ').title()}"
                inc["risk_score"] = min(100.0, max(inc["risk_score"], alert_risk) + 15.0)
                inc["severity"] = "CRITICAL" if inc["risk_score"] >= 85.0 or len(inc["threat_types"]) >= 2 else "HIGH"
                inc["confidence_score"] = min(0.99, round(0.80 + 0.05 * len(inc["threat_types"]), 2))
                if rec_action not in inc["remediation_actions"]:
                    inc["remediation_actions"].insert(0, rec_action)
            else:
                # Repeated or multi-alert escalation
                current_rank = max(SEVERITY_RANK.get(inc["severity"], 2), SEVERITY_RANK.get(alert_sev, 2))
                if inc["alert_count"] >= 3 and current_rank < 4:
                    current_rank += 1
                inc["severity"] = RANK_TO_SEVERITY[current_rank]
                inc["risk_score"] = min(100.0, round(max(inc["risk_score"], alert_risk) + 5.0, 1))
                inc["confidence_score"] = min(0.95, round(0.75 + 0.04 * inc["alert_count"], 2))

            if alert.get("auto_contained") and inc["status"] == "OPEN":
                inc["status"] = "CONTAINED"

            # Move updated incident to top of order
            if inc["incident_id"] in self.incident_order:
                self.incident_order.remove(inc["incident_id"])
            self.incident_order.insert(0, inc["incident_id"])

        alert["incident_id"] = inc["incident_id"]
        return inc

    def mark_contained(self, incident_id: str, note: str = "") -> Optional[Dict[str, Any]]:
        inc = self.incidents.get(incident_id)
        if not inc:
            return None
        if inc["status"] in ("OPEN", "INVESTIGATING"):
            inc["status"] = "CONTAINED"
        inc["updated_at"] = time.time()
        if note and note not in inc["remediation_actions"]:
            inc["remediation_actions"].append(note)
        return inc

    def update_status(
        self,
        incident_id: str,
        status: str,
        actor: str = "SecOps",
        notes: str = "",
    ) -> Optional[Dict[str, Any]]:
        valid = {"OPEN", "INVESTIGATING", "CONTAINED", "RESOLVED"}
        status_upper = status.upper()
        if status_upper not in valid:
            raise ValueError(f"Invalid incident status '{status}'. Must be one of {sorted(valid)}")
        inc = self.incidents.get(incident_id)
        if not inc:
            return None

        now = time.time()
        inc["status"] = status_upper
        inc["updated_at"] = now
        if status_upper == "RESOLVED":
            inc["resolved_at"] = now
        if notes:
            inc["resolution_notes"] = notes
        inc["timeline"].append({
            "timestamp": now,
            "event": f"STATUS_CHANGED_TO_{status_upper}",
            "alert_id": None,
            "severity": inc["severity"],
            "summary": f"Status updated to {status_upper} by {actor}" + (f": {notes}" if notes else ""),
        })
        return inc

    def get_incidents(
        self,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        results = []
        for inc_id in self.incident_order:
            inc = self.incidents[inc_id]
            if status and inc["status"] != status.upper():
                continue
            if severity and inc["severity"] != severity.upper():
                continue
            results.append(inc)
            if len(results) >= limit:
                break
        return results

    def get_incident(self, incident_id: str) -> Optional[Dict[str, Any]]:
        return self.incidents.get(incident_id)

    def get_summary(self) -> Dict[str, Any]:
        all_inc = [self.incidents[i] for i in self.incident_order]
        by_status = {"OPEN": 0, "INVESTIGATING": 0, "CONTAINED": 0, "RESOLVED": 0}
        by_severity = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        correlated_count = 0
        resolution_times = []

        for inc in all_inc:
            by_status[inc["status"]] = by_status.get(inc["status"], 0) + 1
            by_severity[inc["severity"]] = by_severity.get(inc["severity"], 0) + 1
            if inc.get("correlated"):
                correlated_count += 1
            if inc.get("resolved_at"):
                resolution_times.append(inc["resolved_at"] - inc["created_at"])

        mttr = round(sum(resolution_times) / len(resolution_times), 2) if resolution_times else None
        return {
            "total_incidents": len(all_inc),
            "correlated_incidents": correlated_count,
            "by_status": by_status,
            "by_severity": by_severity,
            "mean_time_to_resolve_sec": mttr,
        }
