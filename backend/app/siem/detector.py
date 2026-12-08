"""
SIEM Anomaly Detection & Threat Intelligence Engine.
Identifies brute-force/spraying attacks, impossible travel, behavioral anomalies,
suspicious access patterns, correlates alerts into incidents, and enforces IP/device quarantine.
"""
from typing import Dict, Any, List, Optional, Set
import time

from .geo import resolve_geo, evaluate_travel_feasibility
from .quarantine import QuarantineManager
from .behavior import BehavioralAnalyzer
from .incidents import IncidentManager, classify_severity


class ThreatDetector:
    def __init__(self, max_alerts: int = 500):
        self.max_alerts = max_alerts
        self._alert_seq = 0
        self.alerts: List[Dict[str, Any]] = []

        # Brute-force & spraying tracking
        self.login_attempts: Dict[str, List[float]] = {}  # ip -> timestamps (backwards-compatible)
        self.login_events_by_ip: Dict[str, List[Dict[str, Any]]] = {}
        self.login_events_by_user: Dict[str, List[Dict[str, Any]]] = {}

        # Geo-location tracking
        self.user_locations: Dict[str, Dict[str, Any]] = {}  # username -> latest location dict
        self.user_location_history: Dict[str, List[Dict[str, Any]]] = {}

        # Quarantine sets (kept in sync with QuarantineManager for backwards compatibility)
        self.quarantined_ips: Set[str] = set()
        self.quarantined_devices: Set[str] = set()
        self.quarantine_manager = QuarantineManager()

        # UEBA, Access Patterns, Correlation & Incident History
        self.behavior_analyzer = BehavioralAnalyzer()
        self.incident_manager = IncidentManager()

    def reset(self) -> None:
        """Reset all detector state (primarily for deterministic unit testing)."""
        self._alert_seq = 0
        self.alerts.clear()
        self.login_attempts.clear()
        self.login_events_by_ip.clear()
        self.login_events_by_user.clear()
        self.user_locations.clear()
        self.user_location_history.clear()
        self.quarantined_ips.clear()
        self.quarantined_devices.clear()
        self.quarantine_manager = QuarantineManager()
        self.behavior_analyzer.reset()
        self.incident_manager.reset()

    # ------------------------------------------------------------------ #
    # 1. Improved Brute-Force & Password Spraying Detection
    # ------------------------------------------------------------------ #
    def record_login_attempt(
        self,
        ip: str,
        username: str,
        success: bool,
        country: Optional[str] = None,
        device_id: Optional[str] = None,
        timestamp: Optional[float] = None,
    ) -> Optional[Dict[str, Any]]:
        now = timestamp if timestamp is not None else time.time()

        if success:
            # Check if this success follows multiple recent failures (compromise indicator)
            recent_user_fails = [
                e for e in self.login_events_by_user.get(username, [])
                if (now - e["timestamp"]) <= 300
            ]
            recent_ip_fails = [
                e for e in self.login_events_by_ip.get(ip, [])
                if (now - e["timestamp"]) <= 300
            ]
            if ip in self.login_attempts:
                self.login_attempts[ip] = []

            if len(recent_user_fails) >= 3 or len(recent_ip_fails) >= 3:
                alert = self.create_alert(
                    threat_type="SUSPICIOUS_LOGIN_AFTER_BRUTE_FORCE",
                    severity="CRITICAL",
                    source_ip=ip,
                    username=username,
                    device_id=device_id,
                    description=(
                        f"Successful authentication for '{username}' from {ip} immediately following "
                        f"{max(len(recent_user_fails), len(recent_ip_fails))} recent failed attempts. "
                        f"Possible credential compromise."
                    ),
                    remediation="Force Step-Up MFA verification, audit session, and consider password reset.",
                    metadata={
                        "prior_user_failures": len(recent_user_fails),
                        "prior_ip_failures": len(recent_ip_fails),
                        "country": country,
                    },
                    timestamp=now,
                )
                return alert
            return None

        # Track failed attempt per IP (backwards-compatible list)
        self.login_attempts.setdefault(ip, []).append(now)
        self.login_attempts[ip] = [t for t in self.login_attempts[ip] if (now - t) < 120]

        fail_record = {
            "timestamp": now,
            "ip": ip,
            "username": username,
            "country": country,
            "device_id": device_id,
        }
        ip_events = self.login_events_by_ip.setdefault(ip, [])
        ip_events.append(fail_record)
        self.login_events_by_ip[ip] = [e for e in ip_events if (now - e["timestamp"]) <= 300]

        user_events = self.login_events_by_user.setdefault(username, [])
        user_events.append(fail_record)
        self.login_events_by_user[username] = [e for e in user_events if (now - e["timestamp"]) <= 300]

        triggered_alert: Optional[Dict[str, Any]] = None

        # A. Password Spraying (1 IP failing across >= 3 distinct usernames in 300s)
        distinct_users = {e["username"] for e in self.login_events_by_ip[ip]}
        same_user_300s = [e for e in self.login_events_by_ip[ip] if e["username"] == username]

        if len(distinct_users) >= 3:
            q_rec = self.quarantine_manager.quarantine_ip(
                ip=ip,
                reason="PASSWORD_SPRAYING_ATTACK",
                severity="CRITICAL",
                username=username,
                quarantined_ips_set=self.quarantined_ips,
                now=now,
            )
            triggered_alert = self.create_alert(
                threat_type="PASSWORD_SPRAYING_ATTACK",
                severity="CRITICAL",
                source_ip=ip,
                username=username,
                device_id=device_id,
                description=(
                    f"Password spraying detected from {ip}: failed logins across "
                    f"{len(distinct_users)} distinct accounts ({sorted(distinct_users)}) within 300s. "
                    f"IP quarantined."
                ),
                remediation=f"Quarantined spraying source {ip} for {q_rec['ttl_sec'] // 60} minutes.",
                auto_contained=True,
                metadata={"targeted_users": sorted(distinct_users), "quarantine_ttl_sec": q_rec["ttl_sec"]},
                timestamp=now,
            )

        # B. Rapid Single-IP Brute-Force (>= 3 attempts in 120s) or sustained (>= 5 in 300s)
        elif len(self.login_attempts[ip]) >= 3 or len(same_user_300s) >= 5:
            q_rec = self.quarantine_manager.quarantine_ip(
                ip=ip,
                reason="BRUTE_FORCE_ATTACK",
                severity="CRITICAL",
                username=username,
                quarantined_ips_set=self.quarantined_ips,
                now=now,
            )
            triggered_alert = self.create_alert(
                threat_type="BRUTE_FORCE_ATTACK",
                severity="CRITICAL",
                source_ip=ip,
                username=username,
                device_id=device_id,
                description=(
                    f"Rapid brute-force authentication failure threshold reached "
                    f"({len(self.login_attempts[ip])} attempts in 120s against '{username}'). "
                    f"IP quarantined for {q_rec['ttl_sec']}s (offense #{q_rec['offense_count']})."
                ),
                remediation=f"Automated firewall quarantine applied for {q_rec['ttl_sec'] // 60} minutes.",
                auto_contained=True,
                metadata={
                    "attempts_in_window": len(self.login_attempts[ip]),
                    "quarantine_ttl_sec": q_rec["ttl_sec"],
                    "offense_count": q_rec["offense_count"],
                },
                timestamp=now,
            )

        # C. Distributed Brute-Force (1 account targeted from >= 2 distinct IPs with >= 4 failures in 300s)
        distinct_ips = {e["ip"] for e in self.login_events_by_user[username]}
        if len(distinct_ips) >= 2 and len(self.login_events_by_user[username]) >= 4:
            for offending_ip in distinct_ips:
                self.quarantine_manager.quarantine_ip(
                    ip=offending_ip,
                    reason="DISTRIBUTED_BRUTE_FORCE",
                    severity="CRITICAL",
                    username=username,
                    quarantined_ips_set=self.quarantined_ips,
                    now=now,
                )
            dist_alert = self.create_alert(
                threat_type="DISTRIBUTED_BRUTE_FORCE",
                severity="CRITICAL",
                source_ip=ip,
                username=username,
                device_id=device_id,
                description=(
                    f"Distributed brute-force campaign targeting '{username}': "
                    f"{len(self.login_events_by_user[username])} failures across "
                    f"{len(distinct_ips)} distinct IPs ({sorted(distinct_ips)}) in 300s."
                ),
                remediation="Quarantined participating IPs and enforced temporary account protection.",
                auto_contained=True,
                metadata={"source_ips": sorted(distinct_ips), "total_failures": len(self.login_events_by_user[username])},
                timestamp=now,
            )
            triggered_alert = triggered_alert or dist_alert

        return triggered_alert

    # ------------------------------------------------------------------ #
    # 2. Improved Impossible-Travel Geo-Velocity Detection
    # ------------------------------------------------------------------ #
    def check_impossible_travel(
        self,
        username: str,
        current_country: str,
        current_ip: str,
        city: Optional[str] = None,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        timestamp: Optional[float] = None,
        device_id: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        now = timestamp if timestamp is not None else time.time()
        curr_geo = resolve_geo(current_country, city=city, lat=lat, lon=lon)
        curr_record = {
            "country": current_country,
            "city": curr_geo["city"],
            "ip": current_ip,
            "lat": curr_geo["lat"],
            "lon": curr_geo["lon"],
            "timestamp": now,
        }

        alert: Optional[Dict[str, Any]] = None
        if username in self.user_locations:
            prev = self.user_locations[username]
            # Backfill prev coordinates if caller manually populated self.user_locations[username]
            if prev.get("lat") is None or prev.get("lon") is None:
                prev_geo = resolve_geo(prev.get("country", ""), city=prev.get("city"))
                prev = {**prev, "lat": prev_geo["lat"], "lon": prev_geo["lon"], "city": prev_geo["city"]}

            time_diff_sec = max(0.0, now - float(prev["timestamp"]))
            travel = evaluate_travel_feasibility(prev, curr_geo, time_diff_sec)

            if travel["is_impossible"]:
                dist = travel["distance_km"]
                speed = travel["required_speed_kmh"]
                mins = travel["time_diff_minutes"]

                if dist is not None and speed is not None:
                    sev = "CRITICAL" if speed > 3000.0 or mins < 5.0 else "HIGH"
                    desc = (
                        f"Impossible travel detected for '{username}': authenticated from "
                        f"'{curr_geo['city']}, {current_country}' ({current_ip}) {mins:.1f}m after "
                        f"'{prev.get('city', prev['country'])}, {prev['country']}' ({prev['ip']}). "
                        f"Distance {dist:,.1f} km requires {speed:,.1f} km/h (ceiling {travel['max_feasible_kmh']} km/h)."
                    )
                else:
                    sev = "HIGH"
                    desc = (
                        f"User authenticated from '{current_country}' ({current_ip}) only {int(mins)}m "
                        f"after previous session in '{prev['country']}' ({prev['ip']}). Physical travel impossible."
                    )

                alert = self.create_alert(
                    threat_type="IMPOSSIBLE_TRAVEL_ANOMALY",
                    severity=sev,
                    source_ip=current_ip,
                    username=username,
                    device_id=device_id,
                    description=desc,
                    remediation="Access restricted. Step-Up MFA enforced and session trust penalized.",
                    metadata={
                        "origin": prev,
                        "destination": curr_record,
                        "distance_km": dist,
                        "time_diff_minutes": mins,
                        "required_speed_kmh": speed,
                    },
                    timestamp=now,
                )

        self.user_locations[username] = curr_record
        hist = self.user_location_history.setdefault(username, [])
        hist.append(curr_record)
        if len(hist) > 50:
            hist.pop(0)
        return alert

    # ------------------------------------------------------------------ #
    # 3. Behavioral Anomaly & Suspicious Access Pattern Detection
    # ------------------------------------------------------------------ #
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
        emit_alerts: bool = True,
    ) -> Dict[str, Any]:
        res = self.behavior_analyzer.analyze_behavior(
            username=username,
            role=role,
            device_id=device_id,
            source_ip=source_ip,
            country=country,
            resource=resource,
            trust_score=trust_score,
            timestamp=timestamp,
            hour_override=hour_override,
            update_baseline=update_baseline,
        )
        generated_alerts: List[Dict[str, Any]] = []
        if emit_alerts:
            for f in res["findings"]:
                alert = self.create_alert(
                    threat_type=f["anomaly_type"],
                    severity=f["severity"],
                    source_ip=source_ip,
                    username=username,
                    device_id=device_id,
                    resource=resource,
                    description=f["description"],
                    remediation=f["remediation"],
                    metadata={"behavioral_risk_score": res["risk_score"]},
                    timestamp=timestamp,
                )
                generated_alerts.append(alert)
        res["alerts"] = generated_alerts
        return res

    def record_access_event(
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
        timestamp: Optional[float] = None,
        hour_override: Optional[int] = None,
    ) -> Dict[str, Any]:
        ts = timestamp if timestamp is not None else time.time()
        ip_q = self.is_ip_quarantined(source_ip, now=ts)
        dev_q = self.is_device_quarantined(device_id, now=ts)

        analysis = self.behavior_analyzer.record_access_and_detect_patterns(
            username=username,
            role=role,
            resource=resource,
            decision=decision,
            source_ip=source_ip,
            device_id=device_id,
            action=action,
            source_zone=source_zone,
            target_zone=target_zone,
            trust_score=trust_score,
            is_ip_quarantined=ip_q,
            is_device_quarantined=dev_q,
            timestamp=ts,
            hour_override=hour_override,
        )

        alerts_created: List[Dict[str, Any]] = []
        for pf in analysis["pattern_findings"]:
            auto_contained = False
            if pf["threat_type"] == "SENSITIVE_DATA_EXFILTRATION_RISK" and pf["severity"] == "CRITICAL":
                self.quarantine_device(
                    device_id=device_id,
                    reason="SENSITIVE_DATA_EXFILTRATION_RISK",
                    severity="CRITICAL",
                    username=username,
                    now=ts,
                )
                auto_contained = True
            alert = self.create_alert(
                threat_type=pf["threat_type"],
                severity=pf["severity"],
                source_ip=source_ip,
                username=username,
                device_id=device_id,
                resource=resource,
                target_zone=target_zone,
                description=pf["description"],
                remediation=pf["remediation"],
                auto_contained=auto_contained,
                timestamp=ts,
            )
            alerts_created.append(alert)

        beh = analysis["behavioral_result"]
        for bf in beh["findings"]:
            alert = self.create_alert(
                threat_type=bf["anomaly_type"],
                severity=bf["severity"],
                source_ip=source_ip,
                username=username,
                device_id=device_id,
                resource=resource,
                target_zone=target_zone,
                description=bf["description"],
                remediation=bf["remediation"],
                metadata={"behavioral_risk_score": beh["risk_score"]},
                timestamp=ts,
            )
            alerts_created.append(alert)

        return {
            "alerts": alerts_created,
            "anomalies_detected": beh["anomalies_detected"] + [p["threat_type"] for p in analysis["pattern_findings"]],
            "behavioral_risk_score": beh["risk_score"],
        }

    # ------------------------------------------------------------------ #
    # 4. Lateral Movement & Posture Degradation
    # ------------------------------------------------------------------ #
    def record_lateral_movement_attempt(
        self,
        source_ip: str,
        source_zone: str,
        target_zone: str,
        username: Optional[str] = None,
        device_id: Optional[str] = None,
        timestamp: Optional[float] = None,
    ) -> Dict[str, Any]:
        ts = timestamp if timestamp is not None else time.time()
        q_rec = self.quarantine_manager.quarantine_ip(
            ip=source_ip,
            reason=f"UNAUTHORIZED_LATERAL_MOVEMENT ({source_zone} -> {target_zone})",
            severity="CRITICAL",
            username=username or "attacker_probe",
            quarantined_ips_set=self.quarantined_ips,
            now=ts,
        )
        alert = self.create_alert(
            threat_type="UNAUTHORIZED_LATERAL_MOVEMENT",
            severity="CRITICAL",
            source_ip=source_ip,
            username=username or "attacker_probe",
            device_id=device_id,
            target_zone=target_zone,
            description=(
                f"Direct lateral movement attempted from segment '{source_zone}' to restricted "
                f"segment '{target_zone}'. Micro-segmentation barrier engaged and IP quarantined ({q_rec['ttl_sec']}s)."
            ),
            remediation="Packet dropped, lateral route blackholed, source IP quarantined.",
            auto_contained=True,
            metadata={"source_zone": source_zone, "target_zone": target_zone, "quarantine_ttl_sec": q_rec["ttl_sec"]},
            timestamp=ts,
        )
        return alert

    def record_posture_degradation(
        self,
        device_id: str,
        username: str,
        findings: List[str],
        source_ip: str = "Client-Agent",
        timestamp: Optional[float] = None,
    ) -> Dict[str, Any]:
        ts = timestamp if timestamp is not None else time.time()
        q_rec = self.quarantine_manager.quarantine_device(
            device_id=device_id,
            reason=f"ENDPOINT_POSTURE_DEGRADATION: {'; '.join(findings[:2])}",
            severity="HIGH",
            username=username,
            quarantined_devices_set=self.quarantined_devices,
            now=ts,
        )
        alert = self.create_alert(
            threat_type="ENDPOINT_POSTURE_DEGRADATION",
            severity="HIGH",
            source_ip=source_ip,
            username=username,
            device_id=device_id,
            description=f"Device '{device_id}' security posture degraded mid-session: {'; '.join(findings)}",
            remediation=f"Session revoked, trust penalized, device quarantined for {q_rec['ttl_sec'] // 60}m until remediation.",
            auto_contained=True,
            metadata={"findings": findings, "quarantine_ttl_sec": q_rec["ttl_sec"]},
            timestamp=ts,
        )
        return alert

    # ------------------------------------------------------------------ #
    # 5. Alert Creation, Correlation, Severity & Incident History
    # ------------------------------------------------------------------ #
    def create_alert(
        self,
        threat_type: str,
        severity: str,
        source_ip: str,
        username: str,
        description: str,
        remediation: str,
        device_id: Optional[str] = None,
        resource: Optional[str] = None,
        target_zone: Optional[str] = None,
        auto_contained: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[float] = None,
    ) -> Dict[str, Any]:
        ts = timestamp if timestamp is not None else time.time()
        self._alert_seq += 1

        # Count recent similar alerts for repeat severity boost
        recent_similar = sum(
            1 for a in self.alerts[:50]
            if a["threat_type"] == threat_type
            and (a["username"] == username or a["source_ip"] == source_ip)
            and (ts - a["timestamp"]) <= 300
        )
        classified_sev, risk_score = classify_severity(
            threat_type=threat_type,
            target_zone=target_zone,
            resource=resource,
            repeat_count=recent_similar + 1,
            requested_severity=severity,
        )

        alert = {
            "id": f"ALT-{self._alert_seq:05d}",
            "timestamp": ts,
            "threat_type": threat_type,
            "severity": classified_sev,
            "risk_score": risk_score,
            "source_ip": source_ip,
            "username": username,
            "device_id": device_id or "UNKNOWN",
            "resource": resource,
            "target_zone": target_zone,
            "description": description,
            "remediation": remediation,
            "auto_contained": auto_contained,
            "acknowledged": False,
            "metadata": metadata or {},
        }
        incident = self.incident_manager.correlate_alert(alert)
        if auto_contained:
            self.incident_manager.mark_contained(incident["incident_id"], remediation)

        self.alerts.insert(0, alert)
        if len(self.alerts) > self.max_alerts:
            self.alerts.pop()
        return alert

    def get_alerts(
        self,
        limit: int = 50,
        severity: Optional[str] = None,
        threat_type: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        results = []
        for a in self.alerts:
            if severity and a["severity"] != severity.upper():
                continue
            if threat_type and a["threat_type"] != threat_type.upper():
                continue
            results.append(a)
            if len(results) >= limit:
                break
        return results

    def acknowledge_alert(self, alert_id: str) -> Optional[Dict[str, Any]]:
        for a in self.alerts:
            if a["id"] == alert_id:
                a["acknowledged"] = True
                return a
        return None

    def get_incidents(
        self,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        return self.incident_manager.get_incidents(status=status, severity=severity, limit=limit)

    def get_incident(self, incident_id: str) -> Optional[Dict[str, Any]]:
        return self.incident_manager.get_incident(incident_id)

    def update_incident_status(
        self,
        incident_id: str,
        status: str,
        actor: str = "SecOps",
        notes: str = "",
    ) -> Optional[Dict[str, Any]]:
        return self.incident_manager.update_status(incident_id, status=status, actor=actor, notes=notes)

    # ------------------------------------------------------------------ #
    # 6. Quarantine Methods (Backwards-compatible + Enhanced)
    # ------------------------------------------------------------------ #
    def quarantine_ip(
        self,
        ip: str,
        reason: str = "SIEM_THREAT",
        severity: str = "CRITICAL",
        ttl_sec: Optional[int] = None,
        username: Optional[str] = None,
        incident_id: Optional[str] = None,
        auto: bool = True,
        now: Optional[float] = None,
    ) -> Dict[str, Any]:
        return self.quarantine_manager.quarantine_ip(
            ip=ip,
            reason=reason,
            severity=severity,
            ttl_sec=ttl_sec,
            username=username,
            incident_id=incident_id,
            auto=auto,
            quarantined_ips_set=self.quarantined_ips,
            now=now,
        )

    def quarantine_device(
        self,
        device_id: str,
        reason: str = "ENDPOINT_COMPROMISE",
        severity: str = "HIGH",
        ttl_sec: Optional[int] = None,
        username: Optional[str] = None,
        incident_id: Optional[str] = None,
        auto: bool = True,
        now: Optional[float] = None,
    ) -> Dict[str, Any]:
        return self.quarantine_manager.quarantine_device(
            device_id=device_id,
            reason=reason,
            severity=severity,
            ttl_sec=ttl_sec,
            username=username,
            incident_id=incident_id,
            auto=auto,
            quarantined_devices_set=self.quarantined_devices,
            now=now,
        )

    def is_ip_quarantined(self, ip: str, now: Optional[float] = None) -> bool:
        return self.quarantine_manager.is_ip_quarantined(
            ip, quarantined_ips_set=self.quarantined_ips, now=now
        )

    def is_device_quarantined(self, device_id: str, now: Optional[float] = None) -> bool:
        return self.quarantine_manager.is_device_quarantined(
            device_id, quarantined_devices_set=self.quarantined_devices, now=now
        )

    def clear_quarantine(self, entity: str, actor: str = "SECOPS_MANUAL", reason: str = "Manual quarantine release") -> bool:
        return self.quarantine_manager.clear_quarantine(
            entity=entity,
            actor=actor,
            reason=reason,
            quarantined_ips_set=self.quarantined_ips,
            quarantined_devices_set=self.quarantined_devices,
        )

    def get_quarantined_details(self, now: Optional[float] = None) -> Dict[str, Any]:
        return self.quarantine_manager.get_details(
            quarantined_ips_set=self.quarantined_ips,
            quarantined_devices_set=self.quarantined_devices,
            now=now,
        )

    def get_threat_summary(self) -> Dict[str, Any]:
        by_sev = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        by_type: Dict[str, int] = {}
        for a in self.alerts:
            by_sev[a["severity"]] = by_sev.get(a["severity"], 0) + 1
            by_type[a["threat_type"]] = by_type.get(a["threat_type"], 0) + 1
        q_details = self.get_quarantined_details()
        return {
            "total_alerts": len(self.alerts),
            "unacknowledged_alerts": sum(1 for a in self.alerts if not a.get("acknowledged")),
            "alerts_by_severity": by_sev,
            "alerts_by_type": by_type,
            "incidents": self.incident_manager.get_summary(),
            "quarantined_ips_count": len(q_details["ips"]),
            "quarantined_devices_count": len(q_details["devices"]),
        }


siem_detector = ThreatDetector()
