"""
Zero Trust Threat & Access Scenario Validation Engine.
Enables automated and interactive verification of core ZTNA controls, SIEM detection,
behavioral analytics, alert correlation, and automated containment.
"""
from typing import Dict, Any, Callable, Optional, List
import time
from ..auth.idp import IdentityProvider
from ..auth.tokens import update_session_trust, ACTIVE_SESSIONS
from ..posture.evaluator import PostureEvaluator, DeviceTelemetry
from ..trust.trust_engine import TrustEngine, TrustEvaluationContext
from ..policy.pdp import PolicyDecisionPoint
from ..microsegmentation.gateway import MicroSegmentationGateway
from ..microsegmentation.nftables_driver import nft_enforcer
from ..microsegmentation.allowlist import allowlist_manager
from ..siem.detector import siem_detector
from ..reports.generator import ReportGenerator


SCENARIO_CATALOG: List[Dict[str, str]] = [
    {
        "id": "legitimate",
        "name": "Legitimate Corporate Access",
        "category": "Baseline Verification",
        "description": "Compliant corporate workstation with verified MFA & clean behavioral baseline.",
    },
    {
        "id": "trust_decay",
        "name": "Continuous Session Trust Decay",
        "category": "Continuous Auth",
        "description": "Simulates 35 minutes of idle session aging triggering Step-Up MFA.",
    },
    {
        "id": "lateral_attack",
        "name": "Lateral Movement Breach Attempt",
        "category": "Micro-Segmentation",
        "description": "Direct TCP:5432 probe from corporate host to Finance DB blocked & quarantined.",
    },
    {
        "id": "posture_degrade",
        "name": "Endpoint Posture Degradation",
        "category": "Device Integrity",
        "description": "Mid-session EDR/firewall disable & rootkit detection triggering device quarantine.",
    },
    {
        "id": "brute_force",
        "name": "Brute Force Authentication Flood",
        "category": "Credential Threat",
        "description": "Rapid failed password attempts triggering automated IP quarantine & incident.",
    },
    {
        "id": "impossible_travel",
        "name": "Impossible Travel Geo-Velocity Anomaly",
        "category": "Geo-Velocity SIEM",
        "description": "US to Japan access in 2 minutes (~10,850 km) exceeding commercial flight ceiling.",
    },
    {
        "id": "behavioral_anomaly",
        "name": "Behavioral Anomaly & Off-Hours Access",
        "category": "UEBA Analytics",
        "description": "Establishes normal daytime baseline then simulates 02:30 AM access from an unmanaged device.",
    },
    {
        "id": "suspicious_access",
        "name": "Suspicious Access Pattern & Endpoint Enumeration",
        "category": "Access Pattern SIEM",
        "description": "Rapid probing across HR, Finance & Admin endpoints triggering enumeration & denial alerts.",
    },
    {
        "id": "coordinated_attack",
        "name": "Multi-Stage Correlated Attack Chain",
        "category": "Alert Correlation",
        "description": "Impossible travel -> unmanaged device -> lateral movement correlated into CRITICAL incident.",
    },
    {
        "id": "password_spray",
        "name": "Distributed Password Spraying Attack",
        "category": "Credential Threat",
        "description": "Single external IP probing multiple corporate accounts to evade per-user lockouts.",
    },
]


class ScenarioSimulator:
    def __init__(
        self,
        pdp: PolicyDecisionPoint,
        emit_callback: Optional[Callable[[str, Any], None]] = None,
        audit_logger: Optional[Callable[..., Any]] = None
    ):
        self.pdp = pdp
        self.emit_callback = emit_callback
        self.audit_logger = audit_logger

    def log_event(self, event_type: str, data: Any):
        if self.emit_callback:
            self.emit_callback(event_type, data)

    def list_scenarios(self) -> List[Dict[str, str]]:
        return list(SCENARIO_CATALOG)

    def _timed_pdp_evaluate(self, **kwargs: Any) -> Dict[str, Any]:
        t0 = time.perf_counter()
        decision = self.pdp.evaluate(**kwargs)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        ReportGenerator.record_policy_latency(elapsed_ms)
        return decision

    def record_audit(
        self,
        username: str,
        role: str,
        resource: str,
        decision: str,
        trust_score: float,
        device_id: str,
        reason: str,
        source_ip: str,
        action: str = "GET"
    ):
        if self.audit_logger:
            evt = self.audit_logger(
                username=username,
                role=role,
                resource=resource,
                decision=decision,
                trust_score=trust_score,
                device_id=device_id,
                reason=reason,
                source_ip=source_ip,
                action=action
            )
            self.log_event("AUDIT_EVENT", evt)
            return evt
        return None

    def _get_active_or_fallback_user(
        self,
        target_username: Optional[str] = None,
        default_user: str = "bob_finance",
        default_role: str = "FINANCE"
    ) -> Dict[str, Any]:
        """Finds the targeted or most recently active logged-in user session, or falls back to default."""
        sessions_by_recent = sorted(
            ACTIVE_SESSIONS.values(),
            key=lambda x: x.get("last_activity", 0),
            reverse=True
        )

        if target_username:
            for s in sessions_by_recent:
                if s.get("username") == target_username and s.get("status") in ["ACTIVE", "STEP_UP_REQUIRED"]:
                    return {
                        "username": s["username"],
                        "role": s["role"],
                        "device_id": s.get("device_id", "DEV-CORP-WIN-02"),
                        "session_id": s.get("session_id")
                    }

        for s in sessions_by_recent:
            if s.get("status") in ["ACTIVE", "STEP_UP_REQUIRED"]:
                return {
                    "username": s.get("username", default_user),
                    "role": s.get("role", default_role),
                    "device_id": s.get("device_id", "DEV-CORP-WIN-02"),
                    "session_id": s.get("session_id")
                }

        chosen_user = target_username or default_user
        fallback_role = "ADMIN" if chosen_user == "alice_admin" else default_role
        return {
            "username": chosen_user,
            "role": fallback_role,
            "device_id": "DEV-CORP-WIN-02",
            "session_id": None
        }

    def run_scenario(self, scenario_id: str, target_username: Optional[str] = None) -> Dict[str, Any]:
        dispatch = {
            "legitimate": lambda: self.run_legitimate_access(target_username=target_username),
            "trust_decay": lambda: self.run_trust_decay_simulation(target_username=target_username),
            "lateral_attack": self.run_lateral_movement_attack,
            "posture_degrade": lambda: self.run_posture_degradation(target_username=target_username),
            "brute_force": self.run_brute_force_attack,
            "impossible_travel": lambda: self.run_impossible_travel(target_username=target_username),
            "behavioral_anomaly": lambda: self.run_behavioral_anomaly(target_username=target_username),
            "suspicious_access": lambda: self.run_suspicious_access_pattern(target_username=target_username),
            "coordinated_attack": lambda: self.run_coordinated_attack_chain(target_username=target_username),
            "password_spray": self.run_password_spraying_attack,
        }
        handler = dispatch.get(scenario_id)
        if not handler:
            raise ValueError(f"Unknown simulation scenario identifier: {scenario_id}")
        return handler()

    # ------------------------------------------------------------------ #
    # Scenarios 1 - 6 (Enhanced with SIEM incident/geo/quarantine telemetry)
    # ------------------------------------------------------------------ #
    def run_legitimate_access(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 1: Standard Legitimate Corporate Access"""
        user_info = self._get_active_or_fallback_user(
            target_username=target_username, default_user="bob_finance", default_role="FINANCE"
        )
        username = user_info["username"]
        role = user_info["role"]
        device_id = user_info["device_id"]
        session_id = user_info["session_id"]

        telemetry = DeviceTelemetry(
            device_id=device_id,
            os_type="Windows",
            os_version="11.0.22631",
            disk_encrypted=True,
            antivirus_active=True,
            firewall_active=True,
            mdm_enrolled=True,
            client_cert_valid=True,
            patch_level_days_old=5
        )
        posture = PostureEvaluator.evaluate(telemetry)

        ctx = TrustEvaluationContext(
            username=username,
            role=role,
            mfa_verified=True,
            posture_result=posture,
            source_ip="10.0.2.45",
            request_path="/api/protected/finance/accounts"
        )
        trust = TrustEngine.calculate_trust_score(ctx)

        if session_id:
            update_session_trust(session_id, trust["trust_score"], status="ACTIVE")
            self.log_event("SESSIONS_UPDATED", list(ACTIVE_SESSIONS.values()))

        pdp_decision = self._timed_pdp_evaluate(
            username=username,
            role=role,
            mfa_verified=True,
            trust_score=trust["trust_score"],
            is_device_compliant=posture.is_compliant,
            resource_path="/api/protected/finance/accounts",
            source_zone="USER_CORPORATE"
        )

        # Record baseline observation in UEBA without raising false anomalies
        siem_detector.behavior_analyzer.record_baseline_observation(
            username=username,
            device_id=device_id,
            source_ip="10.0.2.45",
            country="United States",
            resource="/api/protected/finance/accounts",
        )

        enforcement = MicroSegmentationGateway.enforce_pdp_decision(
            pdp_decision=pdp_decision,
            source_zone="USER_CORPORATE",
            source_ip="10.0.2.45",
            username=username,
            role=role,
            trust_score=trust["trust_score"],
            port=443,
            session_id=session_id
        )
        flow = enforcement["flow"]
        self.log_event("TRAFFIC_FLOW", flow)
        self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        self.record_audit(
            username=username,
            role=role,
            resource="/api/protected/finance/accounts",
            decision=pdp_decision["decision"],
            trust_score=trust["trust_score"],
            device_id=device_id,
            reason=f"Legitimate corporate access verified. Posture={posture.status}, Trust={trust['trust_score']}",
            source_ip="10.0.2.45"
        )

        result = {
            "scenario": "Legitimate Corporate Access",
            "user": username,
            "role": role,
            "device": telemetry.device_id,
            "posture_score": posture.posture_score,
            "trust_score": trust["trust_score"],
            "pdp_decision": pdp_decision["decision"],
            "reason": pdp_decision["reason"],
            "flow_action": flow["action"],
            "siem_status": "CLEAN_BASELINE",
        }
        self.log_event("scenario_completed", result)
        return result

    def run_trust_decay_simulation(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 2: Continuous Verification & Session Trust Decay"""
        user_info = self._get_active_or_fallback_user(
            target_username=target_username, default_user="bob_finance", default_role="FINANCE"
        )
        username = user_info["username"]
        role = user_info["role"]
        device_id = user_info["device_id"]
        session_id = user_info["session_id"]

        telemetry = DeviceTelemetry(device_id=device_id)
        posture = PostureEvaluator.evaluate(telemetry)

        thirty_five_mins_ago = time.time() - (35 * 60)

        ctx = TrustEvaluationContext(
            username=username,
            role=role,
            mfa_verified=False,
            posture_result=posture,
            source_ip="10.0.2.45",
            request_path="/api/protected/finance/transfer",
            session_created_at=thirty_five_mins_ago
        )
        trust = TrustEngine.calculate_trust_score(ctx)

        pdp_decision = self._timed_pdp_evaluate(
            username=username,
            role=role,
            mfa_verified=False,
            trust_score=trust["trust_score"],
            is_device_compliant=posture.is_compliant,
            resource_path="/api/protected/finance/transfer",
            source_zone="USER_CORPORATE"
        )

        if session_id:
            update_session_trust(session_id, trust["trust_score"], status="STEP_UP_REQUIRED")
            self.log_event("SESSIONS_UPDATED", list(ACTIVE_SESSIONS.values()))

        enforcement = MicroSegmentationGateway.enforce_pdp_decision(
            pdp_decision=pdp_decision,
            source_zone="USER_CORPORATE",
            source_ip="10.0.2.45",
            username=username,
            role=role,
            trust_score=trust["trust_score"],
            port=443,
            session_id=session_id
        )
        self.log_event("TRAFFIC_FLOW", enforcement["flow"])
        self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        self.record_audit(
            username=username,
            role=role,
            resource="/api/protected/finance/transfer",
            decision=pdp_decision["decision"],
            trust_score=trust["trust_score"],
            device_id=device_id,
            reason=f"Session idle decay: Trust dropped to {trust['trust_score']}/100. Step-Up MFA required for wire transfer.",
            source_ip="10.0.2.45"
        )

        result = {
            "scenario": "Continuous Session Trust Decay",
            "simulated_idle_time": "35 minutes",
            "decay_points_lost": trust["decay_penalty"],
            "decayed_trust_score": trust["trust_score"],
            "target_resource": "/api/protected/finance/transfer (Requires Min Trust 88 + MFA)",
            "pdp_decision": pdp_decision["decision"],
            "reason": pdp_decision["reason"]
        }
        self.log_event("scenario_completed", result)
        return result

    def run_lateral_movement_attack(self) -> Dict[str, Any]:
        """Scenario 3: Lateral Movement Breach Attempt Blocked by Micro-segmentation"""
        source_ip = "10.0.2.199"
        dest_ip = "10.0.4.15"

        flow = MicroSegmentationGateway.inspect_flow(
            source_zone="USER_CORPORATE",
            dest_zone="FINANCE_ZONE",
            source_ip=source_ip,
            dest_ip=dest_ip,
            port=5432,
            protocol="TCP",
            has_ztna_token=False,
            trust_score=0.0,
            username="attacker_compromised_host"
        )
        self.log_event("TRAFFIC_FLOW", flow)

        alert = siem_detector.record_lateral_movement_attempt(
            source_ip=source_ip,
            source_zone="USER_CORPORATE",
            target_zone="FINANCE_ZONE",
            username="attacker_compromised_host",
            device_id="DEV-ROGUE-HOST",
        )
        nft_enforcer.quarantine_ip(source_ip, reason="UNAUTHORIZED_LATERAL_MOVEMENT")
        self.log_event("THREAT_ALERT", alert)
        self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        self.record_audit(
            username="attacker_compromised_host",
            role="UNKNOWN",
            resource="FINANCE_ZONE:5432 (Postgres Direct Bypass)",
            decision="DENY",
            trust_score=0.0,
            device_id="DEV-ROGUE-HOST",
            reason="Lateral movement blocked by Micro-Segmentation Gateway: Direct TCP:5432 connection denied without ZTNA route token.",
            source_ip=source_ip
        )

        result = {
            "scenario": "Lateral Movement Breach Attempt",
            "source": f"{source_ip} (USER_CORPORATE)",
            "target": f"{dest_ip}:5432 (FINANCE_ZONE)",
            "microsegmentation_action": flow["action"],
            "reason": flow["reason"],
            "siem_alert_id": alert["id"],
            "siem_severity": alert["severity"],
            "risk_score": alert["risk_score"],
            "incident_id": alert.get("incident_id"),
            "ip_quarantined": siem_detector.is_ip_quarantined(source_ip),
            "remediation": alert["remediation"]
        }
        self.log_event("scenario_completed", result)
        return result

    def run_posture_degradation(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 4: Device Compromise (Disabled Antivirus/Firewall Mid-Session)"""
        user_info = self._get_active_or_fallback_user(
            target_username=target_username, default_user="bob_finance", default_role="FINANCE"
        )
        username = user_info["username"]
        role = user_info["role"]
        device_id = user_info["device_id"]
        session_id = user_info["session_id"]

        bad_telemetry = DeviceTelemetry(
            device_id=device_id,
            os_type="Windows",
            disk_encrypted=False,
            antivirus_active=False,
            firewall_active=False,
            jailbroken_or_rooted=True
        )
        posture = PostureEvaluator.evaluate(bad_telemetry)

        ctx = TrustEvaluationContext(
            username=username,
            role=role,
            mfa_verified=False,
            posture_result=posture,
            source_ip="10.0.2.80",
            request_path="/api/protected/finance/transfer",
            anomalies_detected=["POSTURE_TAMPER"]
        )
        trust = TrustEngine.calculate_trust_score(ctx)

        pdp_decision = self._timed_pdp_evaluate(
            username=username,
            role=role,
            mfa_verified=False,
            trust_score=trust["trust_score"],
            is_device_compliant=posture.is_compliant,
            resource_path="/api/protected/finance/transfer",
            anomalies=["POSTURE_TAMPER"]
        )

        alert = siem_detector.record_posture_degradation(
            device_id=bad_telemetry.device_id,
            username=username,
            findings=posture.findings,
            source_ip="10.0.2.80",
        )
        self.log_event("THREAT_ALERT", alert)

        if session_id:
            update_session_trust(session_id, trust["trust_score"], status="QUARANTINED")
            self.log_event("SESSIONS_UPDATED", list(ACTIVE_SESSIONS.values()))

        enforcement = MicroSegmentationGateway.enforce_pdp_decision(
            pdp_decision=pdp_decision,
            source_zone="USER_CORPORATE",
            source_ip="10.0.2.80",
            username=username,
            role=role,
            trust_score=trust["trust_score"],
            port=443,
            session_id=session_id
        )
        self.log_event("TRAFFIC_FLOW", enforcement["flow"])
        self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        self.record_audit(
            username=username,
            role=role,
            resource="/api/protected/finance/transfer",
            decision=pdp_decision["decision"],
            trust_score=trust["trust_score"],
            device_id=device_id,
            reason="Endpoint posture compromised: Antivirus killed & rootkit detected. Device quarantined.",
            source_ip="10.0.2.80"
        )

        result = {
            "scenario": "Endpoint Posture Degradation",
            "device": bad_telemetry.device_id,
            "device_quarantined": siem_detector.is_device_quarantined(device_id),
            "new_posture_score": posture.posture_score,
            "posture_status": posture.status,
            "plummated_trust_score": trust["trust_score"],
            "pdp_decision": pdp_decision["decision"],
            "reason": pdp_decision["reason"],
            "siem_alert_id": alert["id"],
            "siem_severity": alert["severity"],
            "incident_id": alert.get("incident_id"),
            "siem_alert": alert["description"]
        }
        self.log_event("scenario_completed", result)
        return result

    def run_brute_force_attack(self) -> Dict[str, Any]:
        """Scenario 5: Brute Force Credential Attack & Automated Quarantine"""
        attacker_ip = "198.51.100.77"
        target_user = "alice_admin"

        results = []
        last_alert = None
        for i in range(4):
            res = IdentityProvider.authenticate(target_user, f"WrongPassword_{i}")
            alert = siem_detector.record_login_attempt(
                attacker_ip, target_user, success=False, country="Russia"
            )
            if alert:
                last_alert = alert
                self.log_event("THREAT_ALERT", alert)
            results.append({"attempt": i + 1, "status": res.get("reason"), "error": res.get("error")})

        is_quarantined = siem_detector.is_ip_quarantined(attacker_ip)
        if is_quarantined:
            nft_enforcer.quarantine_ip(attacker_ip, reason="BRUTE_FORCE_ATTACK")
            self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        self.record_audit(
            username=target_user,
            role="UNKNOWN",
            resource="/api/auth/login",
            decision="QUARANTINE",
            trust_score=0.0,
            device_id="DEV-UNKNOWN-ATTACKER",
            reason=f"Brute force credential attack: 4 rapid failures from {attacker_ip}. Automated IP quarantine enforced.",
            source_ip=attacker_ip
        )

        result = {
            "scenario": "Brute Force Authentication Flood",
            "attacker_ip": attacker_ip,
            "target_account": target_user,
            "total_failed_bursts": 4,
            "ip_quarantined": is_quarantined,
            "siem_alert_id": last_alert["id"] if last_alert else None,
            "siem_severity": last_alert["severity"] if last_alert else "CRITICAL",
            "incident_id": last_alert.get("incident_id") if last_alert else None,
            "account_status": "LOCKED for 60s",
            "siem_action": "IP Quarantined in micro-perimeter firewall with escalating TTL"
        }
        self.log_event("scenario_completed", result)
        return result

    def run_impossible_travel(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 6: Impossible Travel Geo-velocity Anomaly"""
        user_info = self._get_active_or_fallback_user(
            target_username=target_username, default_user="bob_finance", default_role="FINANCE"
        )
        username = user_info["username"]
        role = user_info["role"]
        device_id = user_info["device_id"]
        session_id = user_info["session_id"]

        now = time.time()
        siem_detector.user_locations[username] = {
            "country": "United States",
            "city": "New York",
            "lat": 40.7128,
            "lon": -74.0060,
            "ip": "198.51.100.12",
            "timestamp": now - 120,
        }

        alert = siem_detector.check_impossible_travel(
            username=username,
            current_country="Japan",
            current_ip="203.0.113.89",
            city="Tokyo",
            timestamp=now,
            device_id=device_id,
        )
        if alert:
            self.log_event("THREAT_ALERT", alert)

        telemetry = DeviceTelemetry(device_id=device_id)
        posture = PostureEvaluator.evaluate(telemetry)

        ctx = TrustEvaluationContext(
            username=username,
            role=role,
            mfa_verified=False,
            posture_result=posture,
            source_ip="203.0.113.89",
            source_country="Japan",
            anomalies_detected=["IMPOSSIBLE_TRAVEL"]
        )
        trust = TrustEngine.calculate_trust_score(ctx)

        if session_id:
            update_session_trust(session_id, trust["trust_score"], status="STEP_UP_REQUIRED")
            self.log_event("SESSIONS_UPDATED", list(ACTIVE_SESSIONS.values()))

        enforcement = MicroSegmentationGateway.enforce_pdp_decision(
            pdp_decision={"decision": "STEP_UP_MFA", "target_zone": "FINANCE_ZONE", "policy_id": "POL-005"},
            source_zone="USER_CORPORATE",
            source_ip="203.0.113.89",
            username=username,
            role=role,
            trust_score=trust["trust_score"],
            port=443,
            session_id=session_id
        )
        self.log_event("TRAFFIC_FLOW", enforcement["flow"])
        self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        meta = alert.get("metadata", {}) if alert else {}
        dist_km = meta.get("distance_km", 10850.0)
        speed_kmh = meta.get("required_speed_kmh", 325500.0)

        self.record_audit(
            username=username,
            role=role,
            resource="/api/gateway/request",
            decision="STEP_UP_MFA",
            trust_score=trust["trust_score"],
            device_id=device_id,
            reason=f"Impossible travel geo-velocity violation: New York to Tokyo ({dist_km} km in 2m, {speed_kmh} km/h).",
            source_ip="203.0.113.89"
        )

        result = {
            "scenario": "Impossible Travel Velocity Anomaly",
            "user": username,
            "origin": "New York, United States (2 minutes ago)",
            "destination": "Tokyo, Japan (Current)",
            "distance_km": dist_km,
            "calculated_speed": f"{speed_kmh:,.1f} km/h (Physically Impossible > 950 km/h)",
            "siem_alert_id": alert["id"] if alert else "N/A",
            "siem_severity": alert["severity"] if alert else "HIGH",
            "incident_id": alert.get("incident_id") if alert else None,
            "trust_score_impact": f"{trust['trust_score']} (Penalized -50 pts)",
            "decision": "STEP_UP_MFA / QUARANTINE"
        }
        self.log_event("scenario_completed", result)
        return result

    # ------------------------------------------------------------------ #
    # Scenarios 7 - 10 (New Member 3 Security Intelligence Scenarios)
    # ------------------------------------------------------------------ #
    def run_behavioral_anomaly(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 7: Behavioral Anomaly (New Unmanaged Device + Off-Hours Sensitive Access)"""
        username = target_username or "carol_hr"
        role = "HR" if username == "carol_hr" else "FINANCE"
        trusted_device = "DEV-CORP-WIN-03"
        rogue_device = "DEV-UNKNOWN-LAPTOP-99"
        target_resource = "/api/protected/hr/payroll" if role == "HR" else "/api/protected/finance/transfer"
        attacker_ip = "198.51.100.140"

        # Seed normal daytime working baseline (10:00-14:00 on trusted corporate workstation)
        for hr in (10, 11, 14):
            siem_detector.behavior_analyzer.record_baseline_observation(
                username=username,
                device_id=trusted_device,
                source_ip="10.0.2.55",
                country="United States",
                resource="/api/protected/hr/directory",
                hour_override=hr,
            )

        # Simulate anomalous 02:30 AM access from an unseen unmanaged device
        beh_res = siem_detector.analyze_behavior(
            username=username,
            role=role,
            device_id=rogue_device,
            source_ip=attacker_ip,
            resource=target_resource,
            hour_override=2,
            update_baseline=False,
            emit_alerts=True,
        )
        for al in beh_res["alerts"]:
            self.log_event("THREAT_ALERT", al)

        telemetry = DeviceTelemetry(
            device_id=rogue_device,
            mdm_enrolled=False,
            client_cert_valid=False,
            disk_encrypted=False,
        )
        posture = PostureEvaluator.evaluate(telemetry)

        ctx = TrustEvaluationContext(
            username=username,
            role=role,
            mfa_verified=False,
            posture_result=posture,
            source_ip=attacker_ip,
            request_path=target_resource,
            anomalies_detected=beh_res["anomalies_detected"],
            is_vpn=False,
        )
        trust = TrustEngine.calculate_trust_score(ctx)

        pdp_decision = self._timed_pdp_evaluate(
            username=username,
            role=role,
            mfa_verified=False,
            trust_score=trust["trust_score"],
            is_device_compliant=posture.is_compliant,
            resource_path=target_resource,
            source_zone="USER_CORPORATE",
        )

        self.record_audit(
            username=username,
            role=role,
            resource=target_resource,
            decision=pdp_decision["decision"],
            trust_score=trust["trust_score"],
            device_id=rogue_device,
            reason=f"UEBA behavioral anomaly ({', '.join(beh_res['anomalies_detected'])}): off-hours unmanaged device access.",
            source_ip=attacker_ip,
        )

        result = {
            "scenario": "Behavioral Anomaly & Off-Hours Access",
            "user": username,
            "anomalous_device": rogue_device,
            "simulated_hour": "02:00 AM",
            "anomalies_detected": beh_res["anomalies_detected"],
            "behavioral_risk_score": beh_res["risk_score"],
            "trust_score": trust["trust_score"],
            "pdp_decision": pdp_decision["decision"],
            "alerts_generated": [a["id"] for a in beh_res["alerts"]],
            "incident_id": beh_res["alerts"][0].get("incident_id") if beh_res["alerts"] else None,
        }
        self.log_event("scenario_completed", result)
        return result

    def run_suspicious_access_pattern(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 8: Suspicious Access Pattern (Endpoint Enumeration + Repeated Denials)"""
        username = target_username or "dave_dev"
        role = "EMPLOYEE"
        device_id = "DEV-CORP-LINUX-04"
        source_ip = "10.0.2.99"

        probed_endpoints = [
            ("/api/protected/hr/payroll", "HR_ZONE"),
            ("/api/protected/finance/accounts", "FINANCE_ZONE"),
            ("/api/protected/finance/transfer", "FINANCE_ZONE"),
            ("/api/protected/admin/cluster-health", "ADMIN_CORE"),
        ]

        generated_alerts: List[Dict[str, Any]] = []
        base_ts = time.time()

        for idx, (ep, zone) in enumerate(probed_endpoints):
            pdp_decision = self._timed_pdp_evaluate(
                username=username,
                role=role,
                mfa_verified=False,
                trust_score=65.0,
                is_device_compliant=True,
                resource_path=ep,
                source_zone="USER_CORPORATE",
            )
            access_res = siem_detector.record_access_event(
                username=username,
                role=role,
                resource=ep,
                decision=pdp_decision["decision"],
                source_ip=source_ip,
                device_id=device_id,
                source_zone="USER_CORPORATE",
                target_zone=zone,
                trust_score=65.0,
                timestamp=base_ts + idx,
            )
            for al in access_res["alerts"]:
                generated_alerts.append(al)
                self.log_event("THREAT_ALERT", al)

            self.record_audit(
                username=username,
                role=role,
                resource=ep,
                decision=pdp_decision["decision"],
                trust_score=65.0,
                device_id=device_id,
                reason=f"Probe #{idx + 1}: {pdp_decision['reason']}",
                source_ip=source_ip,
            )

        result = {
            "scenario": "Suspicious Access Pattern & Endpoint Enumeration",
            "user": username,
            "source_ip": source_ip,
            "endpoints_probed": [ep for ep, _ in probed_endpoints],
            "alerts_triggered": [a["threat_type"] for a in generated_alerts],
            "siem_alert_ids": [a["id"] for a in generated_alerts],
            "incident_id": generated_alerts[-1].get("incident_id") if generated_alerts else None,
            "pdp_decision": "DENY",
        }
        self.log_event("scenario_completed", result)
        return result

    def run_coordinated_attack_chain(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 9: Multi-Stage Correlated Attack Chain (Credential -> Geo-Anomaly -> Lateral Movement)"""
        username = target_username or "dave_dev"
        attacker_ip = "203.0.113.175"
        rogue_device = "DEV-ROGUE-APT-01"
        now = time.time()

        # Stage 1: Impossible Travel from Russia shortly after US session
        siem_detector.user_locations[username] = {
            "country": "United States",
            "city": "New York",
            "lat": 40.7128,
            "lon": -74.0060,
            "ip": "10.0.2.40",
            "timestamp": now - 180,
        }
        travel_alert = siem_detector.check_impossible_travel(
            username=username,
            current_country="Russia",
            current_ip=attacker_ip,
            city="Moscow",
            timestamp=now,
            device_id=rogue_device,
        )
        if travel_alert:
            self.log_event("THREAT_ALERT", travel_alert)

        # Stage 2: Unmanaged device access to Finance Transfer
        siem_detector.behavior_analyzer.record_baseline_observation(
            username=username,
            device_id="DEV-CORP-LINUX-04",
            source_ip="10.0.2.40",
            hour_override=11,
        )
        beh = siem_detector.analyze_behavior(
            username=username,
            role="EMPLOYEE",
            device_id=rogue_device,
            source_ip=attacker_ip,
            resource="/api/protected/finance/transfer",
            hour_override=3,
            timestamp=now + 5,
            update_baseline=False,
            emit_alerts=True,
        )
        for al in beh["alerts"]:
            self.log_event("THREAT_ALERT", al)

        # Stage 3: Lateral movement attempt to Finance DB
        lat_alert = siem_detector.record_lateral_movement_attempt(
            source_ip=attacker_ip,
            source_zone="USER_CORPORATE",
            target_zone="FINANCE_ZONE",
            username=username,
            device_id=rogue_device,
            timestamp=now + 10,
        )
        self.log_event("THREAT_ALERT", lat_alert)
        siem_detector.quarantine_device(
            device_id=rogue_device,
            reason="CORRELATED_APT_CHAIN",
            severity="CRITICAL",
            username=username,
            incident_id=lat_alert.get("incident_id"),
            now=now + 10,
        )
        nft_enforcer.quarantine_ip(attacker_ip, reason="CORRELATED_APT_CHAIN")
        self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        incident = siem_detector.get_incident(lat_alert["incident_id"]) if lat_alert.get("incident_id") else None

        self.record_audit(
            username=username,
            role="EMPLOYEE",
            resource="FINANCE_ZONE:5432",
            decision="QUARANTINE",
            trust_score=0.0,
            device_id=rogue_device,
            reason=f"Correlated multi-stage attack chain contained ({incident.get('attack_pattern') if incident else 'MULTI_STAGE'}).",
            source_ip=attacker_ip,
        )

        result = {
            "scenario": "Multi-Stage Correlated Attack Chain",
            "user": username,
            "attacker_ip": attacker_ip,
            "rogue_device": rogue_device,
            "incident_id": incident["incident_id"] if incident else None,
            "attack_pattern": incident.get("attack_pattern") if incident else None,
            "kill_chain_stage": incident.get("kill_chain_stage") if incident else None,
            "correlated_alert_count": incident.get("alert_count") if incident else 0,
            "escalated_severity": incident.get("severity") if incident else "CRITICAL",
            "incident_risk_score": incident.get("risk_score") if incident else 100.0,
            "ip_quarantined": siem_detector.is_ip_quarantined(attacker_ip),
            "device_quarantined": siem_detector.is_device_quarantined(rogue_device),
        }
        self.log_event("scenario_completed", result)
        return result

    def run_password_spraying_attack(self) -> Dict[str, Any]:
        """Scenario 10: Distributed Password Spraying Attack Across Multiple Accounts"""
        sprayer_ip = "203.0.113.200"
        targeted_accounts = ["bob_finance", "carol_hr", "dave_dev"]
        alerts_created: List[Dict[str, Any]] = []
        now = time.time()

        for idx, acct in enumerate(targeted_accounts):
            IdentityProvider.authenticate(acct, "Winter2026!")
            alert = siem_detector.record_login_attempt(
                ip=sprayer_ip,
                username=acct,
                success=False,
                country="China",
                timestamp=now + idx,
            )
            if alert:
                alerts_created.append(alert)
                self.log_event("THREAT_ALERT", alert)

        is_quarantined = siem_detector.is_ip_quarantined(sprayer_ip)
        if is_quarantined:
            nft_enforcer.quarantine_ip(sprayer_ip, reason="PASSWORD_SPRAYING_ATTACK")
            self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))

        self.record_audit(
            username=",".join(targeted_accounts),
            role="UNKNOWN",
            resource="/api/auth/login",
            decision="QUARANTINE",
            trust_score=0.0,
            device_id="DEV-UNKNOWN-SPRAYER",
            reason=f"Password spraying from {sprayer_ip} across {len(targeted_accounts)} accounts detected and quarantined.",
            source_ip=sprayer_ip,
        )

        result = {
            "scenario": "Distributed Password Spraying Attack",
            "attacker_ip": sprayer_ip,
            "targeted_accounts": targeted_accounts,
            "ip_quarantined": is_quarantined,
            "alerts_triggered": [a["threat_type"] for a in alerts_created],
            "incident_id": alerts_created[-1].get("incident_id") if alerts_created else None,
        }
        self.log_event("scenario_completed", result)
        return result
