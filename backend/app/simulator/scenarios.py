"""
Simulation Engine for Demonstrating Zero Trust Network Access Scenarios.
Enables one-click live demonstration of core problem statement requirements.
"""
from typing import Dict, Any, Callable, Optional
import time
from ..auth.idp import IdentityProvider
from ..auth.tokens import create_access_token, get_session, update_session_trust, revoke_session, ACTIVE_SESSIONS
from ..posture.evaluator import PostureEvaluator, DeviceTelemetry
from ..trust.trust_engine import TrustEngine, TrustEvaluationContext
from ..policy.pdp import PolicyDecisionPoint
from ..microsegmentation.gateway import MicroSegmentationGateway
from ..microsegmentation.nftables_driver import nft_enforcer
from ..microsegmentation.allowlist import allowlist_manager
from ..siem.detector import siem_detector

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
        
        # 1. If a specific username was targeted (e.g. from the client portal where Alice or Bob is logged in):
        if target_username:
            for s in sessions_by_recent:
                if s.get("username") == target_username and s.get("status") in ["ACTIVE", "STEP_UP_REQUIRED"]:
                    return {
                        "username": s["username"],
                        "role": s["role"],
                        "device_id": s.get("device_id", "DEV-CORP-WIN-02"),
                        "session_id": s.get("session_id")
                    }
                    
        # 2. Otherwise pick the most recently active session:
        for s in sessions_by_recent:
            if s.get("status") in ["ACTIVE", "STEP_UP_REQUIRED"]:
                return {
                    "username": s.get("username", default_user),
                    "role": s.get("role", default_role),
                    "device_id": s.get("device_id", "DEV-CORP-WIN-02"),
                    "session_id": s.get("session_id")
                }
                
        # 3. Fallback if no sessions exist:
        chosen_user = target_username or default_user
        fallback_role = "ADMIN" if chosen_user == "alice_admin" else default_role
        return {
            "username": chosen_user,
            "role": fallback_role,
            "device_id": "DEV-CORP-WIN-02",
            "session_id": None
        }

    def run_legitimate_access(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 1: Standard Legitimate Corporate Access"""
        user_info = self._get_active_or_fallback_user(target_username=target_username, default_user="bob_finance", default_role="FINANCE")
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
        
        pdp_decision = self.pdp.evaluate(
            username=username,
            role=role,
            mfa_verified=True,
            trust_score=trust["trust_score"],
            is_device_compliant=posture.is_compliant,
            resource_path="/api/protected/finance/accounts",
            source_zone="USER_CORPORATE"
        )
        
        enforcement = MicroSegmentationGateway.enforce_member1_decision(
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
            "flow_action": flow["action"]
        }
        self.log_event("scenario_completed", result)
        return result

    def run_trust_decay_simulation(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 2: Continuous Verification & Session Trust Decay"""
        user_info = self._get_active_or_fallback_user(target_username=target_username, default_user="bob_finance", default_role="FINANCE")
        username = user_info["username"]
        role = user_info["role"]
        device_id = user_info["device_id"]
        session_id = user_info["session_id"]
        
        telemetry = DeviceTelemetry(device_id=device_id)
        posture = PostureEvaluator.evaluate(telemetry)
        
        # Simulate an idle session (35 minutes ago, decaying score by ~30 points)
        thirty_five_mins_ago = time.time() - (35 * 60)
        
        ctx = TrustEvaluationContext(
            username=username,
            role=role,
            mfa_verified=False,  # Session MFA grace period expired
            posture_result=posture,
            source_ip="10.0.2.45",
            request_path="/api/protected/finance/transfer",
            session_created_at=thirty_five_mins_ago
        )
        trust = TrustEngine.calculate_trust_score(ctx)
        
        pdp_decision = self.pdp.evaluate(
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

        enforcement = MicroSegmentationGateway.enforce_member1_decision(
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
        dest_ip = "10.0.4.15"  # Direct connection to Finance core database
        
        # Attacker tries to bypass ZTNA PEP and connect directly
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
        self.log_event("NFTABLES_UPDATED", nft_enforcer.get_status(allowlist_manager.list_rules()))
        
        alert = siem_detector.record_lateral_movement_attempt(
            source_ip=source_ip,
            source_zone="USER_CORPORATE",
            target_zone="FINANCE_ZONE",
            username="attacker_compromised_host"
        )
        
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
            "remediation": alert["remediation"]
        }
        self.log_event("scenario_completed", result)
        return result

    def run_posture_degradation(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 4: Device Compromise (Disabled Antivirus/Firewall Mid-Session)"""
        user_info = self._get_active_or_fallback_user(target_username=target_username, default_user="bob_finance", default_role="FINANCE")
        username = user_info["username"]
        role = user_info["role"]
        device_id = user_info["device_id"]
        session_id = user_info["session_id"]

        # Endpoint agent reports compromised telemetry
        bad_telemetry = DeviceTelemetry(
            device_id=device_id,
            os_type="Windows",
            disk_encrypted=False,     # Unencrypted
            antivirus_active=False,   # EDR stopped!
            firewall_active=False,    # Firewall killed!
            jailbroken_or_rooted=True # Rootkit detected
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
        
        pdp_decision = self.pdp.evaluate(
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
            findings=posture.findings
        )
        
        if session_id:
            update_session_trust(session_id, trust["trust_score"], status="QUARANTINED")
            self.log_event("SESSIONS_UPDATED", list(ACTIVE_SESSIONS.values()))

        enforcement = MicroSegmentationGateway.enforce_member1_decision(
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
            "new_posture_score": posture.posture_score,
            "posture_status": posture.status,
            "plummated_trust_score": trust["trust_score"],
            "pdp_decision": pdp_decision["decision"],
            "reason": pdp_decision["reason"],
            "siem_alert": alert["description"]
        }
        self.log_event("scenario_completed", result)
        return result

    def run_brute_force_attack(self) -> Dict[str, Any]:
        """Scenario 5: Brute Force Credential Attack & Automated Quarantine"""
        attacker_ip = "198.51.100.77"
        target_user = "alice_admin"
        
        results = []
        for i in range(4):
            res = IdentityProvider.authenticate(target_user, f"WrongPassword_{i}")
            alert = siem_detector.record_login_attempt(attacker_ip, target_user, success=False)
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
            "account_status": "LOCKED for 60s",
            "siem_action": "IP Quarantined in micro-perimeter firewall"
        }
        self.log_event("scenario_completed", result)
        return result

    def run_impossible_travel(self, target_username: Optional[str] = None) -> Dict[str, Any]:
        """Scenario 6: Impossible Travel Geo-velocity Anomaly"""
        user_info = self._get_active_or_fallback_user(target_username=target_username, default_user="bob_finance", default_role="FINANCE")
        username = user_info["username"]
        role = user_info["role"]
        device_id = user_info["device_id"]
        session_id = user_info["session_id"]

        # Step 1: User previously recorded in New York, US 2 minutes ago
        siem_detector.user_locations[username] = {
            "country": "United States",
            "ip": "198.51.100.12",
            "timestamp": time.time() - 120  # 2 mins ago
        }
        
        # Step 2: Sudden access from Tokyo, Japan 2 mins later
        alert = siem_detector.check_impossible_travel(
            username=username,
            current_country="Japan",
            current_ip="203.0.113.89"
        )
        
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
        
        # Degrade active session trust score and require Step-Up MFA
        if session_id:
            update_session_trust(session_id, trust["trust_score"], status="STEP_UP_REQUIRED")
            self.log_event("SESSIONS_UPDATED", list(ACTIVE_SESSIONS.values()))

        enforcement = MicroSegmentationGateway.enforce_member1_decision(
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
        
        # Log to official Decision Audit Trail
        self.record_audit(
            username=username,
            role=role,
            resource="/api/gateway/request",
            decision="STEP_UP_MFA",
            trust_score=trust["trust_score"],
            device_id=device_id,
            reason=f"Impossible travel geo-velocity violation: US to Japan in 2m. Trust penalized by -50 points to {trust['trust_score']}.",
            source_ip="203.0.113.89"
        )
        
        result = {
            "scenario": "Impossible Travel Velocity Anomaly",
            "user": username,
            "origin": "United States (2 minutes ago)",
            "destination": "Japan (Current)",
            "calculated_speed": "> 5,000 km/h (Physically Impossible)",
            "siem_alert_id": alert["id"] if alert else "N/A",
            "trust_score_impact": f"{trust['trust_score']} (Penalized -50 pts)",
            "decision": "STEP_UP_MFA / QUARANTINE"
        }
        self.log_event("scenario_completed", result)
        return result
