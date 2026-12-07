"""
Software-Defined Micro-Segmentation Gateway and Lateral Movement PEP.
Enforces default-deny inter-zone isolation, allowlist validation, Linux nftables
synchronization, traffic logging, and integration with Member 1 PDP decisions.
"""
from typing import Dict, Any, List, Optional
import time
from ..config import NETWORK_ZONES
from ..siem.detector import siem_detector
from .allowlist import allowlist_manager
from .nftables_driver import nft_enforcer

# Ring-buffer of permitted & blocked network packet flows
TRAFFIC_FLOW_HISTORY: List[Dict[str, Any]] = []
MAX_FLOW_HISTORY = 250

# High-risk lateral movement ports blocked across zone boundaries by default
RESTRICTED_LATERAL_PORTS = {22, 23, 135, 139, 445, 3389, 5432, 6379, 27017}

ZONE_DEFAULT_IPS: Dict[str, str] = {
    "DMZ_PUBLIC": "10.0.1.30",
    "USER_CORPORATE": "10.0.2.45",
    "HR_ZONE": "10.0.3.20",
    "FINANCE_ZONE": "10.0.4.15",
    "ADMIN_CORE": "10.0.5.10",
}


class MicroSegmentationGateway:
    @staticmethod
    def inspect_flow(
        source_zone: str,
        dest_zone: str,
        source_ip: str,
        dest_ip: str,
        port: int,
        protocol: str = "TCP",
        has_ztna_token: bool = False,
        trust_score: float = 0.0,
        user_role: Optional[str] = None,
        username: Optional[str] = None,
        session_id: Optional[str] = None,
        pdp_decision: Optional[str] = None,
    ) -> Dict[str, Any]:
        now = time.time()
        proto = protocol.upper()
        port = int(port)

        allowed = False
        decision = "BLOCKED_LATERAL_BREACH"
        reason = "Default-Deny: Unbrokered inter-zone communication prohibited by Zero Trust policy"
        rule_id = "NFT_DEFAULT_DENY"
        nft_chain = "forward"
        nft_prefix = "[ZTNA-DEFAULT-DENY]"
        verdict = "DROP"

        # 1. Highest priority: Kernel/SIEM Quarantine enforcement
        if nft_enforcer.is_ip_quarantined(source_ip) or siem_detector.is_ip_quarantined(source_ip):
            rule_id = "NFT_QUARANTINE_DROP"
            nft_prefix = "[ZTNA-QUARANTINE-DROP]"
            reason = f"Packet dropped by nftables quarantine set: {source_ip} is actively isolated"

        # 2. Validate declared zones exist
        elif source_zone not in NETWORK_ZONES or dest_zone not in NETWORK_ZONES:
            rule_id = "NFT_INVALID_ZONE"
            nft_prefix = "[ZTNA-DEFAULT-DENY]"
            reason = f"Default-Deny: Unrecognized network segment ({source_zone} -> {dest_zone})"

        # 3. Check explicit Member 1 PDP negative override (DENY / STEP_UP_MFA / QUARANTINE)
        elif pdp_decision in ("DENY", "STEP_UP_MFA", "QUARANTINE"):
            rule_id = "PDP_DECISION_ENFORCE"
            nft_prefix = "[ZTNA-LATERAL-BLOCK]"
            reason = f"Network enforcement blocked flow based on Member 1 PDP verdict ({pdp_decision})"

        # 4. Block high-risk lateral movement ports across distinct zones
        elif source_zone != dest_zone and port in RESTRICTED_LATERAL_PORTS:
            rule_id = "NFT_LATERAL_PORT_TRAP"
            nft_prefix = "[ZTNA-LATERAL-BLOCK]"
            reason = (
                f"Lateral movement blocked: Direct {proto}:{port} traversal from "
                f"{source_zone} ({source_ip}) to {dest_zone} ({dest_ip}) violates micro-segmentation"
            )

        else:
            # 5. Check active Member 1 PDP ephemeral lease OR inter-zone allowlist
            active_lease = nft_enforcer.has_active_lease(source_ip, dest_ip, port, proto)
            matched_rule = allowlist_manager.match_flow(source_zone, dest_zone, port, proto)

            if not matched_rule:
                rule_id = "NFT_DEFAULT_DENY"
                nft_prefix = "[ZTNA-DEFAULT-DENY]"
                reason = (
                    f"Default-Deny: No inter-zone allowlist rule permits "
                    f"{source_zone} -> {dest_zone} on {proto}:{port}"
                )
            else:
                rule_id = matched_rule["id"]
                nft_chain = "inter_zone_allowlist"
                min_trust = float(matched_rule.get("min_trust", 0))
                allowed_roles = matched_rule.get("allowed_roles", ["*"])
                needs_token = bool(matched_rule.get("requires_ztna_token", True))

                if needs_token and not has_ztna_token and not active_lease:
                    nft_prefix = "[ZTNA-LATERAL-BLOCK]"
                    reason = (
                        f"Direct unbrokered packet from {source_zone} to {dest_zone}:{port} "
                        f"denied without verified ZTNA token (Rule {rule_id})"
                    )
                elif needs_token and trust_score < min_trust:
                    nft_prefix = "[ZTNA-LATERAL-BLOCK]"
                    reason = (
                        f"Lateral traversal blocked by Rule {rule_id}: Trust score {trust_score} "
                        f"below required minimum ({min_trust})"
                    )
                elif (
                    needs_token
                    and "*" not in allowed_roles
                    and user_role not in allowed_roles
                ):
                    nft_prefix = "[ZTNA-LATERAL-BLOCK]"
                    reason = (
                        f"Lateral traversal blocked by Rule {rule_id}: Role '{user_role}' "
                        f"not in allowlisted roles {allowed_roles}"
                    )
                else:
                    allowed = True
                    decision = "FORWARDED"
                    verdict = "ACCEPT"
                    if active_lease:
                        nft_prefix = "[ZTNA-ALLOW] PDP-LEASE:"
                        nft_chain = "forward"
                        reason = (
                            f"Permitted via Member 1 PDP ephemeral nftables lease ({active_lease['lease_id']}) "
                            f"to {dest_zone}:{port} (Trust={trust_score})"
                        )
                    else:
                        nft_prefix = f"[ZTNA-ALLOW] {rule_id}:"
                        reason = (
                            f"Permitted by inter-zone allowlist {rule_id} "
                            f"({source_zone} -> {dest_zone}:{port})"
                        )

        nft_evt = nft_enforcer.record_verdict(
            chain=nft_chain,
            verdict=verdict,
            prefix=nft_prefix,
            source_ip=source_ip,
            dest_ip=dest_ip,
            port=port,
            protocol=proto,
            reason=reason,
        )

        flow_record = {
            "id": f"flow_{int(now * 1000) % 1000000}_{len(TRAFFIC_FLOW_HISTORY)}",
            "timestamp": now,
            "time_str": time.strftime("%H:%M:%S", time.localtime(now)),
            "source_zone": source_zone,
            "source_ip": source_ip,
            "dest_zone": dest_zone,
            "dest_ip": dest_ip,
            "port": port,
            "protocol": proto,
            "action": decision,
            "allowed": allowed,
            "reason": reason,
            "trust_score": trust_score,
            "username": username or "anonymous",
            "user_role": user_role or "NONE",
            "session_id": session_id,
            "rule_id": rule_id,
            "nft_chain": nft_chain,
            "nft_prefix": nft_prefix,
            "nft_log_line": nft_evt["log_line"],
            "enforcement_mode": nft_enforcer.mode,
        }

        TRAFFIC_FLOW_HISTORY.insert(0, flow_record)
        if len(TRAFFIC_FLOW_HISTORY) > MAX_FLOW_HISTORY:
            TRAFFIC_FLOW_HISTORY.pop()

        return flow_record

    @staticmethod
    def enforce_member1_decision(
        pdp_decision: Dict[str, Any],
        source_zone: str,
        source_ip: str,
        username: str,
        role: str,
        trust_score: float,
        port: int = 443,
        protocol: str = "TCP",
        session_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Synchronizes Member 1's Policy Decision Point (PDP) verdict with Member 2's
        Linux nftables enforcement state (dynamic leases & quarantine drop set).
        """
        verdict = pdp_decision.get("decision", "DENY")
        target_zone = pdp_decision.get("target_zone") or "FINANCE_ZONE"
        dest_ip = ZONE_DEFAULT_IPS.get(target_zone, "10.0.4.15")
        policy_id = pdp_decision.get("policy_id", "PDP")

        if verdict == "ALLOW":
            lease = nft_enforcer.grant_lease(
                source_ip=source_ip,
                dest_ip=dest_ip,
                port=port,
                protocol=protocol,
                ttl_sec=300,
                username=username,
                role=role,
                trust_score=trust_score,
                policy_id=policy_id,
                dest_zone=target_zone,
            )
            enforcement_action = "LEASE_GRANTED"
        elif verdict == "QUARANTINE":
            lease = nft_enforcer.quarantine_ip(
                ip=source_ip,
                reason=pdp_decision.get("reason", "PDP_QUARANTINE"),
                timeout_sec=900,
            )
            enforcement_action = "IP_QUARANTINED_IN_NFTABLES"
        else:
            revoked_count = nft_enforcer.revoke_leases_for_ip(source_ip)
            lease = {"revoked_leases": revoked_count, "source_ip": source_ip}
            enforcement_action = "LEASE_REVOKED_DEFAULT_DENY"

        flow = MicroSegmentationGateway.inspect_flow(
            source_zone=source_zone,
            dest_zone=target_zone,
            source_ip=source_ip,
            dest_ip=dest_ip,
            port=port,
            protocol=protocol,
            has_ztna_token=(verdict == "ALLOW"),
            trust_score=trust_score,
            user_role=role,
            username=username,
            session_id=session_id,
            pdp_decision=verdict,
        )

        return {
            "pdp_decision": verdict,
            "enforcement_action": enforcement_action,
            "nft_sync": lease,
            "flow": flow,
        }

    @staticmethod
    def run_lateral_movement_suite() -> Dict[str, Any]:
        """
        Automated verification matrix testing default-deny, inter-zone allowlisting,
        lateral port blocking, quarantine drops, and Member 1 token validation.
        """
        test_cases = [
            {
                "id": "LM-01",
                "name": "Direct Corporate -> Finance DB (TCP:5432, No Token)",
                "params": dict(
                    source_zone="USER_CORPORATE", dest_zone="FINANCE_ZONE",
                    source_ip="10.0.2.199", dest_ip="10.0.4.15", port=5432,
                    has_ztna_token=False, trust_score=0.0, user_role=None, username="rogue_scanner"
                ),
                "expect_allowed": False,
            },
            {
                "id": "LM-02",
                "name": "Direct Corporate -> Admin Core SSH (TCP:22, Even With High Trust)",
                "params": dict(
                    source_zone="USER_CORPORATE", dest_zone="ADMIN_CORE",
                    source_ip="10.0.2.50", dest_ip="10.0.5.10", port=22,
                    has_ztna_token=True, trust_score=95.0, user_role="ADMIN", username="alice_admin"
                ),
                "expect_allowed": False,
            },
            {
                "id": "LM-03",
                "name": "DMZ Edge -> Admin Core Lateral Pivot (TCP:443, No Token)",
                "params": dict(
                    source_zone="DMZ_PUBLIC", dest_zone="ADMIN_CORE",
                    source_ip="10.0.1.99", dest_ip="10.0.5.10", port=443,
                    has_ztna_token=False, trust_score=20.0, user_role="GUEST", username="dmz_pivot"
                ),
                "expect_allowed": False,
            },
            {
                "id": "LM-04",
                "name": "HR Zone -> Finance Zone Cross-Tier Traversal (TCP:443, Role HR)",
                "params": dict(
                    source_zone="HR_ZONE", dest_zone="FINANCE_ZONE",
                    source_ip="10.0.3.25", dest_ip="10.0.4.15", port=443,
                    has_ztna_token=True, trust_score=85.0, user_role="HR", username="carol_hr"
                ),
                "expect_allowed": False,
            },
            {
                "id": "LM-05",
                "name": "Corporate -> Finance API with Insufficient Trust (Trust 55 < 80)",
                "params": dict(
                    source_zone="USER_CORPORATE", dest_zone="FINANCE_ZONE",
                    source_ip="10.0.2.45", dest_ip="10.0.4.15", port=443,
                    has_ztna_token=True, trust_score=55.0, user_role="FINANCE", username="bob_finance"
                ),
                "expect_allowed": False,
            },
            {
                "id": "LM-06",
                "name": "Intra-Zone SMB Lateral Scan (Corporate TCP:445)",
                "params": dict(
                    source_zone="USER_CORPORATE", dest_zone="USER_CORPORATE",
                    source_ip="10.0.2.88", dest_ip="10.0.2.45", port=445,
                    has_ztna_token=False, trust_score=0.0, user_role="EMPLOYEE", username="worm_probe"
                ),
                "expect_allowed": False,
            },
            {
                "id": "LM-07",
                "name": "Allowlisted Corporate -> Finance Treasury API (Valid Token, Trust 92, FINANCE)",
                "params": dict(
                    source_zone="USER_CORPORATE", dest_zone="FINANCE_ZONE",
                    source_ip="10.0.2.45", dest_ip="10.0.4.15", port=443,
                    has_ztna_token=True, trust_score=92.0, user_role="FINANCE", username="bob_finance"
                ),
                "expect_allowed": True,
            },
            {
                "id": "LM-08",
                "name": "Allowlisted Corporate -> Admin Core Control Plane (Valid Token, Trust 96, ADMIN)",
                "params": dict(
                    source_zone="USER_CORPORATE", dest_zone="ADMIN_CORE",
                    source_ip="10.0.2.12", dest_ip="10.0.5.10", port=443,
                    has_ztna_token=True, trust_score=96.0, user_role="ADMIN", username="alice_admin"
                ),
                "expect_allowed": True,
            },
        ]

        results = []
        passed = 0
        for tc in test_cases:
            flow = MicroSegmentationGateway.inspect_flow(**tc["params"])
            ok = flow["allowed"] == tc["expect_allowed"]
            if ok:
                passed += 1
            results.append({
                "test_id": tc["id"],
                "name": tc["name"],
                "expected_allowed": tc["expect_allowed"],
                "actual_allowed": flow["allowed"],
                "passed": ok,
                "action": flow["action"],
                "rule_id": flow["rule_id"],
                "nft_prefix": flow["nft_prefix"],
                "reason": flow["reason"],
            })

        return {
            "suite": "Member 2 Lateral Movement & Default-Deny Verification",
            "timestamp": time.time(),
            "total_tests": len(test_cases),
            "passed": passed,
            "failed": len(test_cases) - passed,
            "all_passed": passed == len(test_cases),
            "enforcement_mode": nft_enforcer.mode,
            "results": results,
        }

    @staticmethod
    def get_traffic_flows(limit: int = 50, action_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        flows = TRAFFIC_FLOW_HISTORY
        if action_filter == "ALLOW":
            flows = [f for f in flows if f["allowed"]]
        elif action_filter == "BLOCK":
            flows = [f for f in flows if not f["allowed"]]
        return flows[:limit]

    @staticmethod
    def get_zone_topology() -> Dict[str, Any]:
        permitted = sum(1 for f in TRAFFIC_FLOW_HISTORY if f["allowed"])
        blocked = sum(1 for f in TRAFFIC_FLOW_HISTORY if not f["allowed"])
        return {
            "zones": list(NETWORK_ZONES.values()),
            "total_flows_inspected": len(TRAFFIC_FLOW_HISTORY),
            "permitted_flows": permitted,
            "blocked_lateral_attempts": blocked,
            "allowlist_rules_count": len([r for r in allowlist_manager.list_rules() if r.get("enabled", True)]),
            "nftables": nft_enforcer.get_status(allowlist_manager.list_rules()),
            "zone_matrix": allowlist_manager.get_zone_matrix(),
        }
