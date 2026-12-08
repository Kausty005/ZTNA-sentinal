"""
Zero Trust Security & Performance Report Generator.
Evaluates compliance against NIST SP 800-207 from live system state and generates
meaningful executive security summaries, Markdown reports, and CSV exports.
"""
from collections import Counter
import csv
import io
import time
from typing import Dict, Any, List, Optional

_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def sanitize_csv_cell(value: Any, default: str = "") -> str:
    """
    Normalize a CSV cell value and neutralize spreadsheet formula injection
    (leading '=', '+', '-', '@', tab, or CR, even after leading whitespace).
    """
    text = default if value is None else str(value)
    text = text.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    if text and (text[0] in _CSV_FORMULA_PREFIXES or text.lstrip()[:1] in {"=", "+", "-", "@"}):
        return f"'{text}"
    return text


class ReportGenerator:
    _latency_samples_ms: List[float] = []
    _max_latency_samples: int = 500

    @classmethod
    def record_policy_latency(cls, latency_ms: float) -> None:
        cls._latency_samples_ms.append(max(0.0, float(latency_ms)))
        if len(cls._latency_samples_ms) > cls._max_latency_samples:
            cls._latency_samples_ms.pop(0)

    @classmethod
    def reset_latency_samples(cls) -> None:
        cls._latency_samples_ms.clear()

    @classmethod
    def get_latency_stats(cls, samples: Optional[List[float]] = None) -> Dict[str, Any]:
        data = cls._latency_samples_ms if samples is None else samples
        if not data:
            return {"avg_ms": 0.0, "p95_ms": 0.0, "max_ms": 0.0, "sample_count": 0}
        ordered = sorted(data)
        p95_idx = min(len(ordered) - 1, int(0.95 * (len(ordered) - 1)))
        return {
            "avg_ms": round(sum(ordered) / len(ordered), 3),
            "p95_ms": round(ordered[p95_idx], 3),
            "max_ms": round(ordered[-1], 3),
            "sample_count": len(ordered),
        }

    @staticmethod
    def _status_from_score(score: float) -> str:
        if score >= 80.0:
            return "COMPLIANT"
        if score >= 50.0:
            return "PARTIAL"
        return "NON_COMPLIANT"

    @staticmethod
    def _rating_from_pct(pct: float) -> str:
        if pct >= 90.0:
            return "MATURE (LEVEL 4/4)"
        if pct >= 75.0:
            return "MANAGED (LEVEL 3/4)"
        if pct >= 55.0:
            return "DEVELOPING (LEVEL 2/4)"
        return "AT RISK (LEVEL 1/4)"

    @classmethod
    def _resolve_live_defaults(
        cls,
        incidents: Optional[List[Dict[str, Any]]],
        policies: Optional[List[Dict[str, Any]]],
        allowlist_rules: Optional[List[Dict[str, Any]]],
        nftables_status: Optional[Dict[str, Any]],
        active_sessions: Optional[List[Dict[str, Any]]],
        quarantined_ips: Optional[List[str]],
        quarantined_devices: Optional[List[str]],
        traffic_flows: Optional[List[Dict[str, Any]]],
    ) -> Dict[str, Any]:
        if incidents is None or quarantined_ips is None or quarantined_devices is None:
            from ..siem.detector import siem_detector
            if incidents is None:
                incidents = siem_detector.get_incidents(limit=200)
            if quarantined_ips is None:
                quarantined_ips = list(siem_detector.quarantined_ips)
            if quarantined_devices is None:
                quarantined_devices = list(siem_detector.quarantined_devices)

        if policies is None:
            from ..config import RESOURCE_POLICIES
            policies = list(RESOURCE_POLICIES)

        if allowlist_rules is None:
            from ..microsegmentation.allowlist import allowlist_manager
            allowlist_rules = allowlist_manager.list_rules()

        if nftables_status is None:
            from ..microsegmentation.nftables_driver import nft_enforcer
            nftables_status = nft_enforcer.get_status(allowlist_rules)

        if active_sessions is None:
            from ..auth.tokens import get_sanitized_telemetry_sessions
            active_sessions = get_sanitized_telemetry_sessions(include_inactive=False)

        if traffic_flows is None:
            from ..microsegmentation.gateway import MicroSegmentationGateway
            traffic_flows = MicroSegmentationGateway.get_traffic_flows(100)

        return {
            "incidents": incidents,
            "policies": policies,
            "allowlist_rules": allowlist_rules,
            "nftables_status": nftables_status,
            "active_sessions": active_sessions,
            "quarantined_ips": set(quarantined_ips),
            "quarantined_devices": set(quarantined_devices),
            "traffic_flows": traffic_flows,
        }

    @classmethod
    def generate_nist_compliance_report(
        cls,
        audit_logs: List[Dict[str, Any]],
        alerts: List[Dict[str, Any]],
        incidents: Optional[List[Dict[str, Any]]] = None,
        policies: Optional[List[Dict[str, Any]]] = None,
        allowlist_rules: Optional[List[Dict[str, Any]]] = None,
        nftables_status: Optional[Dict[str, Any]] = None,
        active_sessions: Optional[List[Dict[str, Any]]] = None,
        quarantined_ips: Optional[List[str]] = None,
        quarantined_devices: Optional[List[str]] = None,
        traffic_flows: Optional[List[Dict[str, Any]]] = None,
        latency_samples: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        """
        Evaluate all 7 NIST SP 800-207 Zero Trust tenets dynamically using actual
        policies, network enforcement state, active sessions, audit logs, SIEM alerts, and incidents.
        """
        ctx = cls._resolve_live_defaults(
            incidents=incidents,
            policies=policies,
            allowlist_rules=allowlist_rules,
            nftables_status=nftables_status,
            active_sessions=active_sessions,
            quarantined_ips=quarantined_ips,
            quarantined_devices=quarantined_devices,
            traffic_flows=traffic_flows,
        )

        pols = ctx["policies"]
        rules = ctx["allowlist_rules"]
        nft = ctx["nftables_status"]
        sessions = ctx["active_sessions"]
        incs = ctx["incidents"]
        q_ips = ctx["quarantined_ips"]
        q_devs = ctx["quarantined_devices"]
        flows = ctx["traffic_flows"]
        latency = cls.get_latency_stats(latency_samples)

        now = time.time()
        total_evaluations = len(audit_logs)
        allowed = sum(1 for log in audit_logs if log.get("decision") == "ALLOW")
        denied = sum(1 for log in audit_logs if log.get("decision") == "DENY")
        step_up = sum(1 for log in audit_logs if log.get("decision") == "STEP_UP_MFA")
        quarantined = sum(1 for log in audit_logs if log.get("decision") == "QUARANTINE")

        recommendations: List[Dict[str, str]] = []

        # --- Tenet 1: All Data & Services as Resources ---
        t1_findings: List[str] = []
        if not pols:
            t1_score = 0.0
            t1_findings.append("No ABAC resource policies are defined in the PDP.")
            recommendations.append({
                "priority": "CRITICAL",
                "tenet": "Tenet #1",
                "action": "Define explicit Zero Trust resource policies for DMZ, HR, Finance, and Admin zones.",
            })
        else:
            expected_zones = {"DMZ_PUBLIC", "HR_ZONE", "FINANCE_ZONE", "ADMIN_CORE"}
            covered_zones = {p.get("zone") for p in pols} & expected_zones
            coverage_pts = (len(covered_zones) / len(expected_zones)) * 40.0
            if len(covered_zones) < len(expected_zones):
                missing = sorted(expected_zones - covered_zones)
                t1_findings.append(f"Missing explicit resource policies for zones: {missing}")

            sensitive_pols = [
                p for p in pols
                if p.get("sensitivity") in ("RESTRICTED", "CONFIDENTIAL", "CRITICAL", "TOP_SECRET")
            ]
            if sensitive_pols:
                strict_count = sum(
                    1 for p in sensitive_pols
                    if p.get("require_mfa") and p.get("require_compliant_device") and float(p.get("min_trust", 0)) >= 70
                )
                strictness_pts = (strict_count / len(sensitive_pols)) * 40.0
                if strict_count < len(sensitive_pols):
                    t1_findings.append(
                        f"Only {strict_count}/{len(sensitive_pols)} sensitive policies enforce MFA, posture & trust >= 70."
                    )
                    recommendations.append({
                        "priority": "HIGH",
                        "tenet": "Tenet #1",
                        "action": "Enforce require_mfa, require_compliant_device, and min_trust >= 70 on all sensitive policies.",
                    })
            else:
                strictness_pts = 20.0
                t1_findings.append("No high-sensitivity resource tiers classified.")

            unguarded_allows = sum(
                1 for log in audit_logs
                if log.get("decision") == "ALLOW" and "DEFAULT_DENY" in str(log.get("reason", ""))
            )
            enforcement_pts = max(0.0, 20.0 - unguarded_allows * 10.0)
            t1_score = round(min(100.0, coverage_pts + strictness_pts + enforcement_pts), 1)
            if not t1_findings:
                t1_findings.append(
                    f"All {len(covered_zones)}/{len(expected_zones)} resource zones covered by {len(pols)} explicit ABAC policies."
                )

        # --- Tenet 2: Secured Inter-Zone Communications ---
        t2_findings: List[str] = []
        default_policy_str = str(nft.get("default_policy", "")).upper()
        has_default_drop = "DROP" in default_policy_str
        t2_score = 40.0 if has_default_drop else 0.0
        if not has_default_drop:
            t2_findings.append(f"Firewall default policy is '{default_policy_str or 'UNKNOWN'}' instead of DROP.")
            recommendations.append({
                "priority": "CRITICAL",
                "tenet": "Tenet #2",
                "action": "Set nftables forward chain policy to DROP (Default-Deny).",
            })

        enabled_rules = [r for r in rules if r.get("enabled", True)]
        if enabled_rules:
            permissive_sensitive = [
                r for r in enabled_rules
                if r.get("dest_zone") in ("HR_ZONE", "FINANCE_ZONE", "ADMIN_CORE")
                and ("*" in r.get("allowed_roles", []) or not r.get("requires_ztna_token", True))
            ]
            rule_pts = max(0.0, 20.0 - len(permissive_sensitive) * 15.0)
            if permissive_sensitive:
                t2_findings.append(
                    f"{len(permissive_sensitive)} allowlist rule(s) expose sensitive zones without ZTNA token/role restriction."
                )
                recommendations.append({
                    "priority": "HIGH",
                    "tenet": "Tenet #2",
                    "action": "Restrict inter-zone allowlist rules on HR/Finance/Admin to explicit roles and ZTNA tokens.",
                })
        else:
            rule_pts = 10.0
            t2_findings.append("No inter-zone allowlist rules loaded (strict isolation).")
        t2_score += rule_pts

        lateral_alerts = [a for a in alerts if a.get("threat_type") == "UNAUTHORIZED_LATERAL_MOVEMENT"]
        uncontained_lateral = [
            a for a in lateral_alerts
            if a.get("source_ip") not in q_ips and not a.get("auto_contained")
        ]
        blocked_lateral_flows = sum(1 for f in flows if f.get("action") == "BLOCKED_LATERAL_BREACH")
        lateral_pts = max(0.0, 40.0 - len(uncontained_lateral) * 20.0)
        if uncontained_lateral:
            t2_findings.append(f"{len(uncontained_lateral)} lateral movement alert(s) lack IP quarantine containment.")
        else:
            t2_findings.append(
                f"Default-Deny nftables active; {blocked_lateral_flows} lateral breach flow(s) blocked."
            )
        t2_score = round(min(100.0, t2_score + lateral_pts), 1)

        # --- Tenet 3: Per-Session Dynamic Access ---
        t3_findings: List[str] = []
        protected_pols = [p for p in pols if p.get("zone") != "DMZ_PUBLIC"]
        if not protected_pols:
            t3_score = 15.0
            t3_findings.append("No protected resource policies enforce per-session trust thresholds.")
        else:
            dynamic_trust_pols = sum(1 for p in protected_pols if float(p.get("min_trust", 0)) >= 60)
            t3_base = (dynamic_trust_pols / len(protected_pols)) * 40.0

            stale_active_sessions = [
                s for s in sessions
                if s.get("status") == "ACTIVE"
                and (
                    float(s.get("current_trust_score", 100)) < 50.0
                    or (s.get("expires_at") is not None and float(s["expires_at"]) < now)
                )
            ]
            t3_session_pts = max(0.0, 30.0 - len(stale_active_sessions) * 15.0)
            if stale_active_sessions:
                t3_findings.append(
                    f"{len(stale_active_sessions)} ACTIVE session(s) have expired or trust < 50 without revocation/step-up."
                )
                recommendations.append({
                    "priority": "HIGH",
                    "tenet": "Tenet #3",
                    "action": "Revoke or force Step-Up MFA on active sessions with expired TTL or trust < 50.",
                })

            low_trust_allows = [
                log for log in audit_logs
                if log.get("decision") == "ALLOW"
                and "/protected/" in str(log.get("resource", ""))
                and float(log.get("trust_score", 100)) < 60.0
            ]
            t3_audit_pts = max(0.0, 30.0 - len(low_trust_allows) * 15.0)
            if low_trust_allows:
                t3_findings.append(f"{len(low_trust_allows)} protected resource ALLOW event(s) had trust < 60.")
            if not t3_findings:
                t3_findings.append(
                    f"{len(sessions)} active session(s) continuously re-evaluated; {step_up} step-up challenge(s) enforced."
                )
            t3_score = round(min(100.0, t3_base + t3_session_pts + t3_audit_pts), 1)

        # --- Tenet 4: Dynamic Contextual Policy ---
        t4_findings: List[str] = []
        if not protected_pols:
            t4_score = 10.0
            t4_findings.append("No dynamic contextual policies configured for protected resources.")
        else:
            contextual_pols = [
                p for p in protected_pols
                if float(p.get("min_trust", 0)) >= 60 and "*" not in p.get("required_roles", [])
            ]
            t4_policy_pts = (len(contextual_pols) / len(protected_pols)) * 50.0

            contextual_alerts = [
                a for a in alerts
                if a.get("threat_type") in (
                    "IMPOSSIBLE_TRAVEL_ANOMALY",
                    "OFF_HOURS_SENSITIVE_ACCESS",
                    "NEW_DEVICE_ANOMALY",
                    "SESSION_RISK_SPIKE",
                )
            ]
            non_allow_events = denied + step_up + quarantined
            unmitigated_context = 0
            if contextual_alerts and total_evaluations > 0 and non_allow_events == 0:
                unmitigated_context = len(contextual_alerts)
            t4_response_pts = max(0.0, 50.0 - unmitigated_context * 15.0)
            if unmitigated_context:
                t4_findings.append(
                    f"{unmitigated_context} contextual anomaly alert(s) without corresponding DENY/STEP_UP enforcement."
                )
            else:
                t4_findings.append(
                    f"{len(contextual_pols)}/{len(protected_pols)} protected policies combine trust, role & device context."
                )
            t4_score = round(min(100.0, t4_policy_pts + t4_response_pts), 1)

        # --- Tenet 5: Asset Integrity & Posture Monitoring ---
        t5_findings: List[str] = []
        if not protected_pols:
            t5_score = 15.0
            t5_findings.append("No protected policies enforce endpoint device posture compliance.")
        else:
            posture_enforced_pols = sum(1 for p in protected_pols if p.get("require_compliant_device"))
            t5_pol_pts = (posture_enforced_pols / len(protected_pols)) * 40.0

            posture_alerts = [a for a in alerts if a.get("threat_type") == "ENDPOINT_POSTURE_DEGRADATION"]
            unquarantined_degraded = [
                a for a in posture_alerts
                if not a.get("auto_contained")
                and (a.get("device_id") and a.get("device_id") not in q_devs)
            ]
            t5_contain_pts = max(0.0, 40.0 - len(unquarantined_degraded) * 20.0)
            if unquarantined_degraded:
                t5_findings.append(
                    f"{len(unquarantined_degraded)} posture-degraded device(s) are not quarantined."
                )
                recommendations.append({
                    "priority": "CRITICAL",
                    "tenet": "Tenet #5",
                    "action": "Quarantine all devices reporting EDR/firewall/encryption failure.",
                })

            unknown_device_allows = [
                log for log in audit_logs
                if log.get("decision") == "ALLOW"
                and "/protected/" in str(log.get("resource", ""))
                and any(tag in str(log.get("device_id", "")).upper() for tag in ("ROGUE", "UNKNOWN"))
            ]
            t5_audit_pts = max(0.0, 20.0 - len(unknown_device_allows) * 10.0)
            if not t5_findings:
                t5_findings.append(
                    f"{posture_enforced_pols}/{len(protected_pols)} protected policies require compliant posture; "
                    f"{len(q_devs)} degraded device(s) isolated."
                )
            t5_score = round(min(100.0, t5_pol_pts + t5_contain_pts + t5_audit_pts), 1)

        # --- Tenet 6: Strict Pre-Access Enforcement ---
        t6_findings: List[str] = []
        if not protected_pols:
            t6_score = 15.0
            t6_findings.append("No pre-access ABAC policies enforced.")
        else:
            weak_pols = [
                p for p in protected_pols
                if float(p.get("min_trust", 0)) < 50 or "*" in p.get("required_roles", [])
            ]
            t6_pol_pts = max(0.0, 40.0 - len(weak_pols) * 15.0)

            unauthorized_role_allows = [
                log for log in audit_logs
                if log.get("decision") == "ALLOW"
                and log.get("role") in ("UNKNOWN", "GUEST")
                and "/protected/" in str(log.get("resource", ""))
            ]
            t6_enf_pts = max(0.0, 40.0 - len(unauthorized_role_allows) * 20.0)
            if unauthorized_role_allows:
                t6_findings.append(f"{len(unauthorized_role_allows)} unauthorized GUEST/UNKNOWN role ALLOW(s) detected.")

            avg_lat = latency["avg_ms"]
            t6_lat_pts = 20.0 if avg_lat <= 50.0 else max(5.0, 20.0 - (avg_lat - 50.0) * 0.2)
            if not t6_findings:
                t6_findings.append(
                    f"Pre-access ABAC gate enforced across {total_evaluations} request(s) "
                    f"(avg latency {avg_lat} ms, {denied + quarantined} blocked)."
                )
            t6_score = round(min(100.0, t6_pol_pts + t6_enf_pts + t6_lat_pts), 1)

        # --- Tenet 7: Continuous Telemetry & Threat SIEM ---
        t7_findings: List[str] = []
        telemetry_active_pts = 40.0 if (total_evaluations > 0 or len(alerts) > 0 or len(flows) > 0) else (25.0 if pols else 10.0)
        if telemetry_active_pts < 40.0:
            t7_findings.append("No live audit or SIEM telemetry events recorded yet in current runtime.")

        crit_high_incs = [i for i in incs if i.get("severity") in ("CRITICAL", "HIGH")]
        open_crit_high = [i for i in crit_high_incs if i.get("status") == "OPEN"]
        if not crit_high_incs:
            containment_pts = 60.0 if (pols or total_evaluations > 0 or len(alerts) > 0) else 25.0
        else:
            contained_ratio = (len(crit_high_incs) - len(open_crit_high)) / len(crit_high_incs)
            containment_pts = round(60.0 * contained_ratio, 1)

        if open_crit_high:
            t7_findings.append(
                f"{len(open_crit_high)}/{len(crit_high_incs)} HIGH/CRITICAL security incident(s) remain OPEN without containment."
            )
            recommendations.append({
                "priority": "CRITICAL",
                "tenet": "Tenet #7",
                "action": f"Investigate and contain {len(open_crit_high)} open HIGH/CRITICAL SIEM incident(s).",
            })
        elif crit_high_incs:
            t7_findings.append(
                f"100% ({len(crit_high_incs)}/{len(crit_high_incs)}) HIGH/CRITICAL SIEM incidents contained or resolved; "
                f"{len(q_ips)} IP(s) and {len(q_devs)} device(s) quarantined."
            )
        elif not t7_findings:
            t7_findings.append("SIEM anomaly, behavioral, access-pattern & correlation engines active with 0 open incidents.")
        t7_score = round(min(100.0, telemetry_active_pts + containment_pts), 1)

        tenets = [
            {
                "tenet_number": 1,
                "title": "All Data & Services as Resources",
                "status": cls._status_from_score(t1_score),
                "score": t1_score,
                "implementation": "Micro-segmented resources governed by explicit PDP ABAC policies",
                "findings": t1_findings,
            },
            {
                "tenet_number": 2,
                "title": "Secured Inter-Zone Communications",
                "status": cls._status_from_score(t2_score),
                "score": t2_score,
                "implementation": "Default-Deny nftables micro-segmentation & inter-zone allowlisting",
                "findings": t2_findings,
            },
            {
                "tenet_number": 3,
                "title": "Per-Session Dynamic Access",
                "status": cls._status_from_score(t3_score),
                "score": t3_score,
                "implementation": "Continuous session trust scoring, decay, and Step-Up MFA enforcement",
                "findings": t3_findings,
            },
            {
                "tenet_number": 4,
                "title": "Dynamic Contextual Policy",
                "status": cls._status_from_score(t4_score),
                "score": t4_score,
                "implementation": "Context-aware PDP factoring identity, posture, geo-velocity & UEBA risk",
                "findings": t4_findings,
            },
            {
                "tenet_number": 5,
                "title": "Asset Integrity & Posture Monitoring",
                "status": cls._status_from_score(t5_score),
                "score": t5_score,
                "implementation": "Continuous endpoint telemetry verification & automated device quarantine",
                "findings": t5_findings,
            },
            {
                "tenet_number": 6,
                "title": "Strict Pre-Access Enforcement",
                "status": cls._status_from_score(t6_score),
                "score": t6_score,
                "implementation": "Default-Deny pre-access ABAC gate enforced prior to workload execution",
                "findings": t6_findings,
            },
            {
                "tenet_number": 7,
                "title": "Continuous Telemetry & Threat SIEM",
                "status": cls._status_from_score(t7_score),
                "score": t7_score,
                "implementation": "Real-time SIEM detection, alert correlation, incident tracking & quarantine",
                "findings": t7_findings,
            },
        ]

        compliance_pct = round(sum(t["score"] for t in tenets) / len(tenets), 1)
        overall_rating = cls._rating_from_pct(compliance_pct)

        severity_counts = Counter(a.get("severity", "LOW") for a in alerts)
        if severity_counts.get("CRITICAL", 0) > 0 and open_crit_high:
            risk_posture = "CRITICAL"
        elif severity_counts.get("HIGH", 0) > 0 and open_crit_high:
            risk_posture = "HIGH"
        elif compliance_pct < 75.0:
            risk_posture = "MODERATE"
        else:
            risk_posture = "LOW"

        return {
            "report_id": f"ZTNA-REP-{int(now)}",
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(now)),
            "framework": "NIST SP 800-207 Zero Trust Architecture",
            "overall_compliance_percentage": compliance_pct,
            "overall_rating": overall_rating,
            "risk_posture": risk_posture,
            "telemetry_summary": {
                "total_requests_evaluated": total_evaluations,
                "allowed_accesses": allowed,
                "denied_violations": denied,
                "step_up_challenges": step_up,
                "quarantine_isolations": quarantined,
                "active_threat_alerts": len(alerts),
                "open_incidents": sum(1 for i in incs if i.get("status") == "OPEN"),
                "contained_incidents": sum(1 for i in incs if i.get("status") == "CONTAINED"),
                "resolved_incidents": sum(1 for i in incs if i.get("status") == "RESOLVED"),
                "quarantined_ips": len(q_ips),
                "quarantined_devices": len(q_devs),
                "avg_policy_evaluation_latency_ms": latency["avg_ms"],
                "p95_policy_evaluation_latency_ms": latency["p95_ms"],
                "latency_sample_count": latency["sample_count"],
            },
            "evaluation_context": {
                "policies_evaluated": len(pols),
                "allowlist_rules_evaluated": len(rules),
                "firewall_default_policy": nft.get("default_policy", "UNKNOWN"),
                "active_sessions_evaluated": len(sessions),
                "incidents_evaluated": len(incs),
            },
            "nist_tenets": tenets,
            "recommendations": recommendations,
        }

    @classmethod
    def generate_security_summary_report(
        cls,
        audit_logs: List[Dict[str, Any]],
        alerts: List[Dict[str, Any]],
        incidents: Optional[List[Dict[str, Any]]] = None,
        quarantine_details: Optional[Dict[str, Any]] = None,
        traffic_flows: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """
        Generate an executive security intelligence & threat analytics report
        covering alert distribution, incident lifecycle, top offending entities,
        targeted resources, quarantine effectiveness, and remediation actions.
        """
        now = time.time()
        if incidents is None or quarantine_details is None:
            from ..siem.detector import siem_detector
            if incidents is None:
                incidents = siem_detector.get_incidents(limit=200)
            if quarantine_details is None:
                quarantine_details = siem_detector.get_quarantined_details(now=now)
        if traffic_flows is None:
            from ..microsegmentation.gateway import MicroSegmentationGateway
            traffic_flows = MicroSegmentationGateway.get_traffic_flows(100)

        alerts_by_sev = Counter(a.get("severity", "LOW") for a in alerts)
        alerts_by_type = Counter(a.get("threat_type", "UNKNOWN") for a in alerts)
        inc_by_status = Counter(i.get("status", "OPEN") for i in incidents)
        inc_by_sev = Counter(i.get("severity", "LOW") for i in incidents)

        ip_counter = Counter(
            a.get("source_ip") for a in alerts
            if a.get("source_ip") and a.get("source_ip") != "Client-Agent"
        )
        user_alert_counter = Counter(
            a.get("username") for a in alerts
            if a.get("username") and a.get("username") not in ("unknown", "anonymous")
        )
        device_alert_counter = Counter(
            a.get("device_id") for a in alerts
            if a.get("device_id") and a.get("device_id") != "UNKNOWN"
        )
        denied_resource_counter = Counter(
            log.get("resource") for log in audit_logs
            if log.get("decision") in ("DENY", "QUARANTINE", "STEP_UP_MFA") and log.get("resource")
        )

        user_trust_samples: Dict[str, List[float]] = {}
        for log in audit_logs:
            u = log.get("username")
            if u and log.get("trust_score") is not None:
                user_trust_samples.setdefault(u, []).append(float(log["trust_score"]))

        top_risk_users = []
        for u in set(list(user_alert_counter.keys()) + list(user_trust_samples.keys())):
            scores = user_trust_samples.get(u, [])
            avg_t = round(sum(scores) / len(scores), 1) if scores else None
            alert_cnt = user_alert_counter.get(u, 0)
            if alert_cnt > 0 or (avg_t is not None and avg_t < 75.0):
                top_risk_users.append({
                    "username": u,
                    "alert_count": alert_cnt,
                    "avg_trust_score": avg_t,
                    "min_trust_score": round(min(scores), 1) if scores else None,
                })
        top_risk_users.sort(key=lambda item: (-item["alert_count"], item["avg_trust_score"] or 100.0))

        total_reqs = len(audit_logs)
        blocked_reqs = sum(1 for l in audit_logs if l.get("decision") in ("DENY", "QUARANTINE", "STEP_UP_MFA"))
        block_rate = round((blocked_reqs / total_reqs) * 100.0, 1) if total_reqs > 0 else 0.0

        correlated_incidents = [i for i in incidents if i.get("correlated")]
        open_incidents = [i for i in incidents if i.get("status") == "OPEN"]

        recommendations: List[str] = []
        if open_incidents:
            recommendations.append(
                f"Triage {len(open_incidents)} open security incident(s) (highest severity: "
                f"{max((i.get('severity', 'LOW') for i in open_incidents), key=lambda s: {'LOW':1,'MEDIUM':2,'HIGH':3,'CRITICAL':4}.get(s,0))})."
            )
        if alerts_by_type.get("BRUTE_FORCE_ATTACK", 0) or alerts_by_type.get("PASSWORD_SPRAYING_ATTACK", 0):
            recommendations.append("Enforce phishing-resistant MFA across all privileged accounts and review locked credentials.")
        if alerts_by_type.get("IMPOSSIBLE_TRAVEL_ANOMALY", 0):
            recommendations.append("Audit geo-velocity anomalies and verify whether corporate VPN exit nodes or token theft occurred.")
        if alerts_by_type.get("ENDPOINT_POSTURE_DEGRADATION", 0):
            recommendations.append("Remediate quarantined endpoints (EDR, firewall, disk encryption) via MDM before lifting isolation.")
        if alerts_by_type.get("ENDPOINT_ENUMERATION", 0) or alerts_by_type.get("UNAUTHORIZED_LATERAL_MOVEMENT", 0):
            recommendations.append("Verify micro-segmentation inter-zone allowlists and inspect compromised corporate hosts for malware.")
        if not recommendations:
            recommendations.append("No active threat remediation required; maintain continuous posture and trust monitoring.")

        executive_summary = (
            f"Evaluated {total_reqs} access request(s) ({blocked_reqs} blocked/challenged, {block_rate}% mitigation rate) "
            f"and processed {len(alerts)} SIEM alert(s) correlated into {len(incidents)} incident(s) "
            f"({len(correlated_incidents)} multi-alert correlated chain(s)). "
            f"Currently {len(quarantine_details.get('ips', []))} IP(s) and "
            f"{len(quarantine_details.get('devices', []))} device(s) are under active quarantine."
        )

        return {
            "report_id": f"ZTNA-SEC-{int(now)}",
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(now)),
            "executive_summary": executive_summary,
            "access_analytics": {
                "total_requests": total_reqs,
                "allowed_requests": sum(1 for l in audit_logs if l.get("decision") == "ALLOW"),
                "blocked_or_challenged": blocked_reqs,
                "mitigation_rate_pct": block_rate,
                "blocked_network_flows": sum(1 for f in traffic_flows if not f.get("allowed", True)),
            },
            "threat_breakdown": {
                "total_alerts": len(alerts),
                "by_severity": {k: alerts_by_sev.get(k, 0) for k in ("CRITICAL", "HIGH", "MEDIUM", "LOW")},
                "by_type": dict(alerts_by_type.most_common()),
            },
            "incident_analytics": {
                "total_incidents": len(incidents),
                "correlated_attack_chains": len(correlated_incidents),
                "by_status": {k: inc_by_status.get(k, 0) for k in ("OPEN", "INVESTIGATING", "CONTAINED", "RESOLVED")},
                "by_severity": {k: inc_by_sev.get(k, 0) for k in ("CRITICAL", "HIGH", "MEDIUM", "LOW")},
                "recent_incidents": incidents[:10],
            },
            "top_risk_entities": {
                "top_offending_ips": [{"ip": ip, "alerts": cnt} for ip, cnt in ip_counter.most_common(5)],
                "top_risk_users": top_risk_users[:5],
                "top_flagged_devices": [{"device_id": d, "alerts": cnt} for d, cnt in device_alert_counter.most_common(5)],
                "most_targeted_resources": [{"resource": r, "blocked_hits": cnt} for r, cnt in denied_resource_counter.most_common(5)],
            },
            "quarantine_effectiveness": {
                "active_quarantined_ips": len(quarantine_details.get("ips", [])),
                "active_quarantined_devices": len(quarantine_details.get("devices", [])),
                "ip_details": quarantine_details.get("ip_details", []),
                "device_details": quarantine_details.get("device_details", []),
                "recent_quarantine_actions": quarantine_details.get("history", [])[:15],
            },
            "recommendations": recommendations,
        }

    @classmethod
    def generate_markdown_report(
        cls,
        audit_logs: List[Dict[str, Any]],
        alerts: List[Dict[str, Any]],
        incidents: Optional[List[Dict[str, Any]]] = None,
        **kwargs: Any,
    ) -> str:
        """Render a comprehensive Markdown security & NIST SP 800-207 compliance report."""
        nist = cls.generate_nist_compliance_report(audit_logs, alerts, incidents=incidents, **kwargs)
        sec = cls.generate_security_summary_report(audit_logs, alerts, incidents=incidents)

        lines = [
            f"# ZTNA Sentinel Security & Compliance Report ({nist['report_id']})",
            f"**Generated:** {nist['generated_at']}  ",
            f"**Framework:** {nist['framework']}  ",
            f"**Overall Compliance:** {nist['overall_compliance_percentage']}% — {nist['overall_rating']}  ",
            f"**Current Risk Posture:** {nist['risk_posture']}",
            "",
            "## Executive Summary",
            sec["executive_summary"],
            "",
            "## NIST SP 800-207 Tenet Evaluation",
            "| Tenet | Title | Status | Score | Key Findings |",
            "|---|---|---|---|---|",
        ]
        for t in nist["nist_tenets"]:
            findings_str = "; ".join(t.get("findings", [])).replace("|", "/")
            lines.append(
                f"| #{t['tenet_number']} | {t['title']} | {t['status']} | {t['score']}% | {findings_str} |"
            )

        lines.extend([
            "",
            "## SIEM Threat & Incident Breakdown",
            f"- **Total Alerts:** {sec['threat_breakdown']['total_alerts']} "
            f"(CRITICAL: {sec['threat_breakdown']['by_severity']['CRITICAL']}, "
            f"HIGH: {sec['threat_breakdown']['by_severity']['HIGH']}, "
            f"MEDIUM: {sec['threat_breakdown']['by_severity']['MEDIUM']}, "
            f"LOW: {sec['threat_breakdown']['by_severity']['LOW']})",
            f"- **Total Incidents:** {sec['incident_analytics']['total_incidents']} "
            f"(Correlated Chains: {sec['incident_analytics']['correlated_attack_chains']}, "
            f"OPEN: {sec['incident_analytics']['by_status']['OPEN']}, "
            f"CONTAINED: {sec['incident_analytics']['by_status']['CONTAINED']}, "
            f"RESOLVED: {sec['incident_analytics']['by_status']['RESOLVED']})",
            f"- **Active Quarantines:** {sec['quarantine_effectiveness']['active_quarantined_ips']} IP(s), "
            f"{sec['quarantine_effectiveness']['active_quarantined_devices']} Device(s)",
            "",
            "## Prioritized Recommendations",
        ])
        for rec in sec["recommendations"]:
            lines.append(f"- {rec}")

        return "\n".join(lines)

    @staticmethod
    def generate_csv_logs(audit_logs: List[Dict[str, Any]]) -> str:
        headers = ["timestamp", "username", "role", "resource", "decision", "trust_score", "device_id", "reason"]
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(headers)
        for log in audit_logs:
            writer.writerow([
                sanitize_csv_cell(log.get("timestamp", "")),
                sanitize_csv_cell(log.get("username", "anonymous"), default="anonymous"),
                sanitize_csv_cell(log.get("role", "none"), default="none"),
                sanitize_csv_cell(log.get("resource", "")),
                sanitize_csv_cell(log.get("decision", "")),
                sanitize_csv_cell(log.get("trust_score", "")),
                sanitize_csv_cell(log.get("device_id", "unknown"), default="unknown"),
                sanitize_csv_cell(log.get("reason", "")),
            ])
        return buf.getvalue().rstrip("\n")

    @staticmethod
    def generate_incidents_csv(incidents: List[Dict[str, Any]]) -> str:
        headers = [
            "incident_id", "title", "severity", "risk_score", "status",
            "attack_pattern", "alert_count", "affected_users", "source_ips", "affected_devices",
        ]
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(headers)
        for inc in incidents:
            writer.writerow([
                sanitize_csv_cell(inc.get("incident_id", "")),
                sanitize_csv_cell(inc.get("title", "")),
                sanitize_csv_cell(inc.get("severity", "")),
                sanitize_csv_cell(inc.get("risk_score", "")),
                sanitize_csv_cell(inc.get("status", "")),
                sanitize_csv_cell(inc.get("attack_pattern") or "SINGLE_VECTOR"),
                sanitize_csv_cell(inc.get("alert_count", 0)),
                sanitize_csv_cell(";".join(inc.get("affected_users", []))),
                sanitize_csv_cell(";".join(inc.get("source_ips", []))),
                sanitize_csv_cell(";".join(inc.get("affected_devices", []))),
            ])
        return buf.getvalue().rstrip("\n")
