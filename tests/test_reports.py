"""
Unit & API Integration tests for Member 3 Dynamic NIST SP 800-207 Evaluation
and Meaningful Security Reports.
"""
import base64
import copy
import hashlib
import hmac
import struct
import time

import pytest
from fastapi.testclient import TestClient

from backend.app import config, main
from backend.app.config import RESOURCE_POLICIES
from backend.app.reports.generator import ReportGenerator
from backend.app.siem.detector import siem_detector
from backend.app.main import app, AUDIT_LOGS
from backend.app.auth import idp, tokens
from backend.app.auth.idp import TOTP_PERIOD_SECONDS, USERS_DB, IdentityProvider
from backend.app.auth.tokens import ACTIVE_SESSIONS
from backend.app.microsegmentation.nftables_driver import nft_enforcer


def _totp(secret_b32: str, ts: float) -> str:
    key = base64.b32decode(secret_b32, casefold=False)
    step = int(ts // TOTP_PERIOD_SECONDS)
    msg = struct.pack(">Q", step)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return f"{code % 1_000_000:06d}"


@pytest.fixture(autouse=True)
def reset_state():
    users_snapshot = copy.deepcopy(USERS_DB)
    policies_snapshot = copy.deepcopy(main.pdp_engine.policies)
    siem_detector.reset()
    AUDIT_LOGS.clear()
    ACTIVE_SESSIONS.clear()
    tokens._WS_TICKETS.clear()
    nft_enforcer.quarantined_ips.clear()
    nft_enforcer.dynamic_leases.clear()
    ReportGenerator.reset_latency_samples()
    yield
    USERS_DB.clear()
    USERS_DB.update(users_snapshot)
    main.pdp_engine.policies = policies_snapshot
    siem_detector.reset()
    AUDIT_LOGS.clear()
    ACTIVE_SESSIONS.clear()
    tokens._WS_TICKETS.clear()
    nft_enforcer.quarantined_ips.clear()
    nft_enforcer.dynamic_leases.clear()
    ReportGenerator.reset_latency_samples()


class TestDynamicNistCompliance:
    def test_empty_policies_drops_nist_score(self):
        rep = ReportGenerator.generate_nist_compliance_report(
            audit_logs=[],
            alerts=[],
            incidents=[],
            policies=[],
            allowlist_rules=[],
            nftables_status={"default_policy": "ACCEPT"},
            active_sessions=[],
            quarantined_ips=[],
            quarantined_devices=[],
            traffic_flows=[],
            latency_samples=[],
        )
        assert rep["overall_compliance_percentage"] < 40.0
        assert rep["overall_rating"] == "AT RISK (LEVEL 1/4)"
        assert rep["nist_tenets"][0]["score"] == 0.0
        assert rep["nist_tenets"][0]["status"] == "NON_COMPLIANT"
        assert len(rep["recommendations"]) >= 2

    def test_open_critical_incidents_and_unquarantined_device_reduce_scores(self):
        alerts = [
            {
                "id": "ALT-00001",
                "threat_type": "ENDPOINT_POSTURE_DEGRADATION",
                "severity": "CRITICAL",
                "device_id": "DEV-COMPROMISED-1",
                "source_ip": "10.0.2.88",
                "auto_contained": False,
            }
        ]
        incidents = [
            {
                "incident_id": "INC-0001",
                "severity": "CRITICAL",
                "status": "OPEN",
            }
        ]
        rep = ReportGenerator.generate_nist_compliance_report(
            audit_logs=[{"decision": "ALLOW", "resource": "/api/protected/finance/accounts", "trust_score": 45.0, "device_id": "DEV-ROGUE"}],
            alerts=alerts,
            incidents=incidents,
            policies=list(RESOURCE_POLICIES),
            allowlist_rules=[],
            nftables_status={"default_policy": "DROP (Default-Deny)"},
            active_sessions=[{"status": "ACTIVE", "current_trust_score": 30.0}],
            quarantined_ips=[],
            quarantined_devices=[],
            traffic_flows=[],
            latency_samples=[0.42, 0.58],
        )
        t3 = rep["nist_tenets"][2]
        t5 = rep["nist_tenets"][4]
        t7 = rep["nist_tenets"][6]
        assert t3["score"] < 80.0
        assert t5["score"] < 80.0
        assert t7["score"] < 60.0
        assert rep["telemetry_summary"]["avg_policy_evaluation_latency_ms"] == 0.5
        assert rep["telemetry_summary"]["open_incidents"] == 1

    def test_healthy_contained_system_achieves_mature_compliance(self):
        rep = ReportGenerator.generate_nist_compliance_report(
            audit_logs=[
                {"decision": "ALLOW", "resource": "/api/protected/finance/accounts", "trust_score": 92.0, "device_id": "DEV-CORP-WIN-02", "role": "FINANCE"},
                {"decision": "DENY", "resource": "/api/protected/admin/cluster-health", "trust_score": 65.0, "device_id": "DEV-CORP-LINUX-04", "role": "EMPLOYEE"},
            ],
            alerts=[
                {
                    "id": "ALT-00001",
                    "threat_type": "UNAUTHORIZED_LATERAL_MOVEMENT",
                    "severity": "CRITICAL",
                    "source_ip": "10.0.2.199",
                    "auto_contained": True,
                }
            ],
            incidents=[
                {"incident_id": "INC-0001", "severity": "CRITICAL", "status": "CONTAINED"}
            ],
            policies=list(RESOURCE_POLICIES),
            allowlist_rules=[
                {"id": "AL-002", "dest_zone": "HR_ZONE", "allowed_roles": ["HR"], "requires_ztna_token": True, "enabled": True}
            ],
            nftables_status={"default_policy": "DROP (Default-Deny)"},
            active_sessions=[{"status": "ACTIVE", "current_trust_score": 92.0}],
            quarantined_ips=["10.0.2.199"],
            quarantined_devices=[],
            traffic_flows=[{"action": "BLOCKED_LATERAL_BREACH", "allowed": False}],
            latency_samples=[0.35, 0.45],
        )
        assert rep["overall_compliance_percentage"] >= 90.0
        assert rep["overall_rating"] == "MATURE (LEVEL 4/4)"
        assert rep["telemetry_summary"]["avg_policy_evaluation_latency_ms"] == 0.4


class TestSecurityReportsAndExports:
    def test_security_summary_markdown_and_csv_exports(self):
        alerts = [
            {
                "id": "ALT-00001",
                "threat_type": "BRUTE_FORCE_ATTACK",
                "severity": "CRITICAL",
                "source_ip": "198.51.100.77",
                "username": "alice_admin",
                "device_id": "DEV-UNKNOWN",
            }
        ]
        logs = [
            {
                "timestamp": 1700000000,
                "username": "alice_admin",
                "role": "ADMIN",
                "resource": "/api/auth/login",
                "decision": "QUARANTINE",
                "trust_score": 0.0,
                "device_id": "DEV-UNKNOWN",
                "reason": "Brute force",
                "source_ip": "198.51.100.77",
                "action": "POST",
            }
        ]
        incidents = [
            {
                "incident_id": "INC-0001",
                "title": "Brute Force Attack",
                "severity": "CRITICAL",
                "risk_score": 90.0,
                "status": "CONTAINED",
                "attack_pattern": None,
                "alert_count": 1,
                "correlated": False,
                "affected_users": ["alice_admin"],
                "source_ips": ["198.51.100.77"],
                "affected_devices": [],
            }
        ]

        summary = ReportGenerator.generate_security_summary_report(
            audit_logs=logs,
            alerts=alerts,
            incidents=incidents,
            quarantine_details={"ips": ["198.51.100.77"], "devices": [], "ip_details": [], "device_details": [], "history": []},
            traffic_flows=[{"allowed": False}],
        )
        assert summary["access_analytics"]["mitigation_rate_pct"] == 100.0
        assert summary["top_risk_entities"]["top_offending_ips"][0]["ip"] == "198.51.100.77"
        assert summary["quarantine_effectiveness"]["active_quarantined_ips"] == 1

        md = ReportGenerator.generate_markdown_report(
            audit_logs=logs,
            alerts=alerts,
            incidents=incidents,
            policies=list(RESOURCE_POLICIES),
            allowlist_rules=[],
            nftables_status={"default_policy": "DROP"},
            active_sessions=[],
            quarantined_ips=["198.51.100.77"],
            quarantined_devices=[],
            traffic_flows=[],
            latency_samples=[0.5],
        )
        assert "# ZTNA Sentinel Security & Compliance Report" in md
        assert "## NIST SP 800-207 Tenet Evaluation" in md

        csv_logs = ReportGenerator.generate_csv_logs(logs)
        assert "timestamp,username,role,resource,decision,trust_score,device_id,reason" in csv_logs
        assert "alice_admin" in csv_logs

        csv_inc = ReportGenerator.generate_incidents_csv(incidents)
        assert "INC-0001" in csv_inc
        assert "CONTAINED" in csv_inc


class TestFastApiMember3Endpoints:
    def test_siem_simulator_and_reports_api_flow(self, monkeypatch):
        fake_now = time.time() - 120.0
        monkeypatch.setattr(idp.time, "time", lambda: fake_now)
        monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
        monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)

        client = TestClient(app)

        IdentityProvider.enroll_mfa("alice_admin")
        login_res = client.post(
            "/api/auth/login",
            json={"username": "alice_admin", "password": "AdminPass2026!", "source_ip": "10.0.2.10"},
        )
        assert login_res.status_code == 200, login_res.text
        step_tok = login_res.json()["token"]["access_token"]
        mfa_res = client.post(
            "/api/auth/mfa/verify",
            headers={"Authorization": f"Bearer {step_tok}"},
            json={"mfa_code": _totp(USERS_DB["alice_admin"]["mfa_secret"], fake_now)},
        )
        assert mfa_res.status_code == 200, mfa_res.text
        hdrs = {"Authorization": f"Bearer {mfa_res.json()['access_token']}"}

        # List scenarios
        r_list = client.get("/api/simulator/scenarios", headers=hdrs)
        assert r_list.status_code == 200
        assert len(r_list.json()) == 10

        # Run coordinated attack
        r_coord = client.post("/api/simulator/run/coordinated_attack", headers=hdrs)
        assert r_coord.status_code == 200
        coord_data = r_coord.json()
        assert coord_data["escalated_severity"] == "CRITICAL"
        inc_id = coord_data["incident_id"]

        # Query SIEM endpoints
        r_alerts = client.get("/api/siem/alerts?severity=CRITICAL", headers=hdrs)
        assert r_alerts.status_code == 200
        assert len(r_alerts.json()) >= 1

        r_inc = client.get(f"/api/siem/incidents/{inc_id}", headers=hdrs)
        assert r_inc.status_code == 200
        assert r_inc.json()["incident_id"] == inc_id

        r_upd = client.post(
            f"/api/siem/incidents/{inc_id}/status",
            headers=hdrs,
            json={"status": "RESOLVED", "actor": "gauri", "notes": "Contained & verified"},
        )
        assert r_upd.status_code == 200
        assert r_upd.json()["incident"]["status"] == "RESOLVED"

        r_sum = client.get("/api/siem/summary", headers=hdrs)
        assert r_sum.status_code == 200
        assert r_sum.json()["total_alerts"] >= 1

        r_q = client.get("/api/siem/quarantined", headers=hdrs)
        assert r_q.status_code == 200
        assert "ip_details" in r_q.json()

        # Query Reports endpoints
        r_nist = client.get("/api/reports/nist", headers=hdrs)
        assert r_nist.status_code == 200
        assert "nist_tenets" in r_nist.json()

        r_sec = client.get("/api/reports/security-summary", headers=hdrs)
        assert r_sec.status_code == 200
        assert "executive_summary" in r_sec.json()

        r_md = client.get("/api/reports/export/markdown", headers=hdrs)
        assert r_md.status_code == 200
        assert "NIST SP 800-207" in r_md.text

        r_ic = client.get("/api/reports/incidents/csv", headers=hdrs)
        assert r_ic.status_code == 200
        assert inc_id in r_ic.text
