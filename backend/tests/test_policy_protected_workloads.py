"""
Unit and integration tests for Member 1 Phase 3 Step 1:
Policy Decision Point (PDP) hardening and centralized protected-workload enforcement.
"""
import base64
import copy
import hashlib
import hmac
from pathlib import Path
import struct
import sys
import time

from fastapi.testclient import TestClient
import pytest

# Ensure `backend/` is importable regardless of pytest working directory
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import main  # noqa: E402
from app.auth import idp, tokens  # noqa: E402
from app.auth.idp import TOTP_PERIOD_SECONDS, USERS_DB, IdentityProvider  # noqa: E402
from app.auth.tokens import (  # noqa: E402
    ACTIVE_SESSIONS,
    create_access_token,
    get_session,
    update_session_trust,
)
from app.policy.pdp import PolicyDecisionPoint  # noqa: E402
from app.siem.detector import siem_detector  # noqa: E402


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
    ACTIVE_SESSIONS.clear()
    main.AUDIT_LOGS.clear()
    siem_detector.alerts.clear()
    siem_detector.login_attempts.clear()
    siem_detector.user_locations.clear()
    siem_detector.quarantined_ips.clear()
    siem_detector.quarantined_devices.clear()
    yield
    USERS_DB.clear()
    USERS_DB.update(users_snapshot)
    main.pdp_engine.policies = policies_snapshot
    ACTIVE_SESSIONS.clear()
    main.AUDIT_LOGS.clear()
    siem_detector.alerts.clear()
    siem_detector.login_attempts.clear()
    siem_detector.user_locations.clear()
    siem_detector.quarantined_ips.clear()
    siem_detector.quarantined_devices.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


def _login_and_maybe_mfa(
    client: TestClient,
    username: str,
    password: str,
    *,
    ts: float,
    ip: str = "10.0.2.45",
    country: str = "United States",
    source_zone: str = "USER_CORPORATE",
    device_telemetry: dict | None = None,
    verify_mfa: bool = True,
):
    payload = {
        "username": username,
        "password": password,
        "source_ip": ip,
        "country": country,
        "source_zone": source_zone,
    }
    if device_telemetry is not None:
        payload["device_telemetry"] = device_telemetry

    login_res = client.post("/api/auth/login", json=payload)
    assert login_res.status_code == 200, login_res.text
    data = login_res.json()
    token = data["token"]["access_token"]
    sid = data["token"]["session_id"]

    if data["mfa_required"] and verify_mfa:
        secret = USERS_DB[username]["mfa_secret"]
        mfa_res = client.post(
            "/api/auth/mfa/verify",
            headers={"Authorization": f"Bearer {token}"},
            json={"mfa_code": _totp(secret, ts)},
        )
        assert mfa_res.status_code == 200, mfa_res.text
        token = mfa_res.json()["access_token"]

    return token, sid, data


# ----------------- Unit Tests for PDP Weaknesses ----------------- #

def test_pdp_exact_resource_matching_and_prefix_boundary_attacks():
    pdp = PolicyDecisionPoint()

    # Exact matches work
    assert pdp.get_policy_for_resource("/api/public/announcements")["id"] == "POL-001"
    assert pdp.get_policy_for_resource("/api/protected/hr/directory/")["id"] == "POL-002"

    # Prefix-boundary attacks must NOT match
    for evil in (
        "/api/public/announcements_evil",
        "/api/public/announcements/extra",
        "/api/protected/hr/directory2",
        "/api/protected/hr/directory/leak",
        "/api/protected/unknown/resource",
    ):
        res = pdp.evaluate(
            username="alice_admin",
            role="ADMIN",
            mfa_verified=True,
            trust_score=100.0,
            is_device_compliant=True,
            resource_path=evil,
            action="GET",
            source_zone="USER_CORPORATE",
        )
        assert res["decision"] == "DENY"
        assert res["policy_id"] == "DEFAULT_DENY_FALLBACK"

    # Explicit segment-bounded wildcard still respects '/' boundaries
    pdp.add_policy(
        {
            "id": "POL-DOCS",
            "resource": "/api/protected/docs/*",
            "zone": "HR_ZONE",
            "allowed_actions": ["GET"],
            "min_trust": 60,
            "required_roles": ["EMPLOYEE"],
            "require_mfa": False,
            "require_compliant_device": True,
            "sensitivity": "INTERNAL",
        }
    )
    assert pdp.get_policy_for_resource("/api/protected/docs/handbook")["id"] == "POL-DOCS"
    assert pdp.get_policy_for_resource("/api/protected/docs_evil") is None


def test_pdp_enforces_actions_and_source_zones():
    pdp = PolicyDecisionPoint()

    # GET on POST-only transfer endpoint must be denied
    get_transfer = pdp.evaluate(
        username="bob_finance",
        role="FINANCE",
        mfa_verified=True,
        trust_score=95.0,
        is_device_compliant=True,
        resource_path="/api/protected/finance/transfer",
        action="GET",
        source_zone="USER_CORPORATE",
    )
    assert get_transfer["decision"] == "DENY"
    assert "Action Unauthorized" in get_transfer["reason"]

    # DELETE on GET-only HR directory must be denied
    del_hr = pdp.evaluate(
        username="alice_admin",
        role="ADMIN",
        mfa_verified=True,
        trust_score=95.0,
        is_device_compliant=True,
        resource_path="/api/protected/hr/directory",
        action="DELETE",
        source_zone="USER_CORPORATE",
    )
    assert del_hr["decision"] == "DENY"

    # Source zone DMZ_PUBLIC or unknown zone must be denied for protected zones
    dmz_access = pdp.evaluate(
        username="alice_admin",
        role="ADMIN",
        mfa_verified=True,
        trust_score=98.0,
        is_device_compliant=True,
        resource_path="/api/protected/admin/cluster-health",
        action="GET",
        source_zone="DMZ_PUBLIC",
    )
    assert dmz_access["decision"] == "DENY"
    assert "Source Zone Unauthorized" in dmz_access["reason"]

    hr_to_admin = pdp.evaluate(
        username="alice_admin",
        role="ADMIN",
        mfa_verified=True,
        trust_score=98.0,
        is_device_compliant=True,
        resource_path="/api/protected/admin/cluster-health",
        action="GET",
        source_zone="HR_ZONE",
    )
    assert hr_to_admin["decision"] == "DENY"


def test_pdp_admin_does_not_bypass_mandatory_controls():
    pdp = PolicyDecisionPoint()
    pdp.add_policy(
        {
            "id": "POL-FIN-ONLY",
            "resource": "/api/protected/finance/audit-vault",
            "zone": "FINANCE_ZONE",
            "allowed_actions": ["GET"],
            "allowed_source_zones": ["FINANCE_ZONE"],
            "min_trust": 85,
            "required_roles": ["FINANCE"],  # ADMIN deliberately excluded
            "require_mfa": True,
            "require_compliant_device": True,
            "sensitivity": "CRITICAL",
        }
    )

    admin_res = pdp.evaluate(
        username="alice_admin",
        role="ADMIN",
        mfa_verified=True,
        trust_score=99.0,
        is_device_compliant=True,
        resource_path="/api/protected/finance/audit-vault",
        action="GET",
        source_zone="FINANCE_ZONE",
    )
    assert admin_res["decision"] == "DENY"
    assert "Role Unauthorized" in admin_res["reason"]

    # Explicit DENY effect blocks even ADMIN
    pdp.add_policy(
        {
            "id": "POL-EXPLICIT-DENY",
            "resource": "/api/protected/admin/breakglass",
            "zone": "ADMIN_CORE",
            "effect": "DENY",
            "allowed_actions": ["GET"],
            "min_trust": 0,
            "required_roles": ["ADMIN"],
            "require_mfa": False,
            "require_compliant_device": False,
        }
    )
    deny_res = pdp.evaluate(
        username="alice_admin",
        role="ADMIN",
        mfa_verified=True,
        trust_score=100.0,
        is_device_compliant=True,
        resource_path="/api/protected/admin/breakglass",
        action="GET",
        source_zone="ADMIN_CORE",
    )
    assert deny_res["decision"] == "DENY"


def test_pdp_anomalies_impossible_travel_and_posture_tamper():
    pdp = PolicyDecisionPoint()

    travel_res = pdp.evaluate(
        username="bob_finance",
        role="FINANCE",
        mfa_verified=False,
        trust_score=65.0,
        is_device_compliant=True,
        resource_path="/api/protected/finance/accounts",
        action="GET",
        source_zone="USER_CORPORATE",
        anomalies=["IMPOSSIBLE_TRAVEL"],
    )
    assert travel_res["decision"] == "STEP_UP_MFA"

    tamper_res = pdp.evaluate(
        username="bob_finance",
        role="FINANCE",
        mfa_verified=True,
        trust_score=95.0,
        is_device_compliant=True,
        resource_path="/api/protected/finance/accounts",
        action="GET",
        source_zone="USER_CORPORATE",
        anomalies=["POSTURE_TAMPER"],
    )
    assert tamper_res["decision"] == "QUARANTINE"


# ----------------- Integration Tests for Protected Workloads ----------------- #

def test_unauthorized_guest_and_role_mismatch_denied_and_audited(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # Unauthenticated access rejected
    assert client.get("/api/protected/hr/directory").status_code == 401

    # GUEST (mallory_attacker) spoofing a corporate device_id triggers POSTURE_TAMPER -> QUARANTINE
    mallory_tok, mallory_sid, _ = _login_and_maybe_mfa(
        client,
        "mallory_attacker",
        "RoguePass2026!",
        ts=fake_now,
        device_telemetry={
            "device_id": "DEV-CORP-WIN-03",
            "disk_encrypted": True,
            "antivirus_active": True,
            "firewall_active": True,
            "mdm_enrolled": True,
            "client_cert_valid": True,
        },
    )
    r_mallory = client.get(
        "/api/protected/hr/directory",
        headers={"Authorization": f"Bearer {mallory_tok}"},
    )
    assert r_mallory.status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "QUARANTINE"
    assert main.AUDIT_LOGS[0]["session_id"] == mallory_sid
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-002"

    # A compliant GUEST on their own registered device is still denied by role (POL-002 -> DENY)
    guest_tok = create_access_token(
        "guest_user",
        "GUEST",
        "DEV-CORP-WIN-03",
        90.0,
        metadata={
            "source_zone": "USER_CORPORATE",
            "device_telemetry": {"device_id": "DEV-CORP-WIN-03"},
        },
    )["access_token"]
    r_guest = client.get(
        "/api/protected/hr/directory",
        headers={"Authorization": f"Bearer {guest_tok}"},
    )
    assert r_guest.status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert "Role Unauthorized" in main.AUDIT_LOGS[0]["reason"]

    # Dave (EMPLOYEE) can access HR directory, but is denied on finance/accounts, hr/payroll, admin
    dave_tok, _, _ = _login_and_maybe_mfa(client, "dave_dev", "DevPass2026!", ts=fake_now, ip="10.0.2.46")
    assert (
        client.get("/api/protected/hr/directory", headers={"Authorization": f"Bearer {dave_tok}"}).status_code
        == 200
    )
    assert (
        client.get("/api/protected/finance/accounts", headers={"Authorization": f"Bearer {dave_tok}"}).status_code
        == 403
    )
    assert (
        client.get("/api/protected/hr/payroll", headers={"Authorization": f"Bearer {dave_tok}"}).status_code
        == 403
    )
    assert (
        client.get("/api/protected/admin/cluster-health", headers={"Authorization": f"Bearer {dave_tok}"}).status_code
        == 403
    )


def test_hr_directory_hr_payroll_finance_accounts_transfer_and_admin_policies(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    IdentityProvider.enroll_mfa("bob_finance")

    # Carol (HR, no MFA yet): allowed on HR directory, denied on HR payroll (requires MFA) & finance
    carol_tok, _, _ = _login_and_maybe_mfa(client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.50")
    assert (
        client.get("/api/protected/hr/directory", headers={"Authorization": f"Bearer {carol_tok}"}).status_code
        == 200
    )
    assert (
        client.get("/api/protected/hr/payroll", headers={"Authorization": f"Bearer {carol_tok}"}).status_code
        == 403
    )
    assert (
        client.post(
            "/api/protected/finance/transfer",
            headers={"Authorization": f"Bearer {carol_tok}"},
            json={"amount": "$50,000.00"},
        ).status_code
        == 403
    )

    # Bob (FINANCE, with MFA): allowed on finance/accounts & finance/transfer; denied on admin & hr/payroll
    bob_tok, _, _ = _login_and_maybe_mfa(client, "bob_finance", "FinancePass2026!", ts=fake_now, ip="10.0.2.51")
    assert (
        client.get("/api/protected/finance/accounts", headers={"Authorization": f"Bearer {bob_tok}"}).status_code
        == 200
    )
    transfer_ok = client.post(
        "/api/protected/finance/transfer",
        headers={"Authorization": f"Bearer {bob_tok}"},
        json={"amount": "$250,000.00"},
    )
    assert transfer_ok.status_code == 200
    assert transfer_ok.json()["status"] == "DISPATCHED"

    assert (
        client.get("/api/protected/admin/cluster-health", headers={"Authorization": f"Bearer {bob_tok}"}).status_code
        == 403
    )
    assert (
        client.get("/api/protected/hr/payroll", headers={"Authorization": f"Bearer {bob_tok}"}).status_code
        == 403
    )

    # Alice (ADMIN, with MFA): allowed on admin cluster-health
    alice_tok, _, _ = _login_and_maybe_mfa(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.52")
    admin_res = client.get(
        "/api/protected/admin/cluster-health",
        headers={"Authorization": f"Bearer {alice_tok}"},
    )
    assert admin_res.status_code == 200
    assert admin_res.json()["caller"] == "alice_admin"


def test_insufficient_trust_and_time_decay_block_finance_transfer(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("bob_finance")
    bob_tok, bob_sid, _ = _login_and_maybe_mfa(client, "bob_finance", "FinancePass2026!", ts=fake_now)

    # Lower trust below 88 (e.g. 82) -> finance/accounts (>=80) ok, finance/transfer (>=88) denied
    update_session_trust(bob_sid, 82.0)
    assert (
        client.get("/api/protected/finance/accounts", headers={"Authorization": f"Bearer {bob_tok}"}).status_code
        == 200
    )
    r_transfer = client.post(
        "/api/protected/finance/transfer",
        headers={"Authorization": f"Bearer {bob_tok}"},
        json={"amount": "$100,000.00"},
    )
    assert r_transfer.status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-005"

    # Simulate 25 min decay (within 30m idle timeout) -> trust drops below 80 -> accounts also denied
    fake_now += 25 * 60
    r_accounts = client.get(
        "/api/protected/finance/accounts",
        headers={"Authorization": f"Bearer {bob_tok}"},
    )
    assert r_accounts.status_code == 403


def test_noncompliant_device_posture_and_missing_posture_fail_closed(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # 1. Ordinary posture degradation (AV/firewall/encryption disabled, NO rootkit):
    #    must DENY as noncompliant, NOT misclassify as POSTURE_TAMPER or QUARANTINE
    bad_telemetry = {
        "device_id": "DEV-CORP-WIN-03",
        "os_type": "Windows",
        "disk_encrypted": False,
        "antivirus_active": False,
        "firewall_active": False,
        "mdm_enrolled": True,
        "client_cert_valid": True,
        "jailbroken_or_rooted": False,
    }
    carol_tok, carol_sid, _ = _login_and_maybe_mfa(
        client, "carol_hr", "HRPass2026!", ts=fake_now, device_telemetry=bad_telemetry
    )
    assert "POSTURE_TAMPER" not in get_session(carol_sid)["metadata"]["anomalies"]

    r_hr = client.get(
        "/api/protected/hr/directory",
        headers={"Authorization": f"Bearer {carol_tok}"},
    )
    assert r_hr.status_code == 403
    assert "Posture" in r_hr.json()["detail"]
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert get_session(carol_sid)["status"] == "ACTIVE"

    # 2. Session created without stored posture telemetry fails closed with DENY (not POSTURE_TAMPER)
    no_posture_resp = create_access_token(
        "carol_hr", "HR", "DEV-CORP-WIN-03", 90.0, metadata={"source_zone": "USER_CORPORATE"}
    )
    no_posture_token = no_posture_resp["access_token"]
    no_posture_sid = no_posture_resp["session_id"]
    r_no_posture = client.get(
        "/api/protected/hr/directory",
        headers={"Authorization": f"Bearer {no_posture_token}"},
    )
    assert r_no_posture.status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert "Posture" in main.AUDIT_LOGS[0]["reason"]
    assert get_session(no_posture_sid)["status"] == "ACTIVE"


def test_posture_spoofing_and_device_mismatch_distinguished_from_ordinary_failure(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # A. Noncompliant session cannot self-heal by submitting fresh compliant telemetry
    bad_telemetry = {
        "device_id": "DEV-CORP-WIN-03",
        "disk_encrypted": False,
        "antivirus_active": False,
        "firewall_active": True,
        "mdm_enrolled": True,
        "client_cert_valid": True,
    }
    carol_tok, carol_sid, _ = _login_and_maybe_mfa(
        client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.70", device_telemetry=bad_telemetry
    )
    spoof_heal = client.post(
        "/api/access/evaluate",
        headers={"Authorization": f"Bearer {carol_tok}"},
        json={
            "resource": "/api/protected/hr/directory",
            "action": "GET",
            "device_telemetry": {
                "device_id": "DEV-CORP-WIN-03",
                "disk_encrypted": True,
                "antivirus_active": True,
                "firewall_active": True,
                "mdm_enrolled": True,
                "client_cert_valid": True,
            },
        },
    )
    assert spoof_heal.status_code == 200
    assert spoof_heal.json()["decision"] == "QUARANTINE"
    assert "POSTURE_TAMPER" in get_session(carol_sid)["metadata"]["anomalies"]
    assert get_session(carol_sid)["metadata"]["posture"]["is_compliant"] is False

    # B. Device-ID mismatch on telemetry triggers POSTURE_TAMPER without overwriting stored posture
    dave_tok, dave_sid, _ = _login_and_maybe_mfa(
        client, "dave_dev", "DevPass2026!", ts=fake_now, ip="10.0.2.71"
    )
    mismatch_eval = client.post(
        "/api/access/evaluate",
        headers={"Authorization": f"Bearer {dave_tok}"},
        json={
            "resource": "/api/protected/hr/directory",
            "action": "GET",
            "device_telemetry": {
                "device_id": "DEV-CORP-MAC-01",
                "disk_encrypted": True,
                "antivirus_active": True,
            },
        },
    )
    assert mismatch_eval.status_code == 200
    assert mismatch_eval.json()["decision"] == "QUARANTINE"
    assert get_session(dave_sid)["metadata"]["device_telemetry"]["device_id"] == "DEV-CORP-LINUX-04"
    assert "POSTURE_TAMPER" in get_session(dave_sid)["metadata"]["anomalies"]


def test_quarantined_device_and_posture_tamper_quarantine_session(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("bob_finance")
    bob_tok, bob_sid, _ = _login_and_maybe_mfa(client, "bob_finance", "FinancePass2026!", ts=fake_now)

    # Device becomes quarantined in SIEM -> protected request triggers QUARANTINE
    siem_detector.quarantined_devices.add("DEV-CORP-WIN-02")
    r_q = client.get(
        "/api/protected/finance/accounts",
        headers={"Authorization": f"Bearer {bob_tok}"},
    )
    assert r_q.status_code == 403
    assert get_session(bob_sid)["status"] == "QUARANTINED"

    # Actual posture tampering (jailbroken_or_rooted=True) via /api/access/evaluate quarantines session
    IdentityProvider.enroll_mfa("alice_admin")
    alice_tok, alice_sid, _ = _login_and_maybe_mfa(
        client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.55"
    )
    tamper_eval = client.post(
        "/api/access/evaluate",
        headers={"Authorization": f"Bearer {alice_tok}"},
        json={
            "resource": "/api/protected/admin/cluster-health",
            "action": "GET",
            "device_telemetry": {
                "device_id": "DEV-CORP-MAC-01",
                "jailbroken_or_rooted": True,
                "antivirus_active": False,
            },
        },
    )
    assert tamper_eval.status_code == 200
    assert tamper_eval.json()["decision"] == "QUARANTINE"
    assert get_session(alice_sid)["status"] == "QUARANTINED"


def test_impossible_travel_and_source_zone_spoofing_blocked(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")

    # Seed recent US login then immediately login from Japan -> IMPOSSIBLE_TRAVEL
    _login_and_maybe_mfa(
        client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.60", country="United States"
    )
    travel_tok, travel_sid, _ = _login_and_maybe_mfa(
        client, "carol_hr", "HRPass2026!", ts=fake_now, ip="203.0.113.88", country="Japan"
    )
    assert "IMPOSSIBLE_TRAVEL" in get_session(travel_sid)["metadata"]["anomalies"]
    assert get_session(travel_sid)["metadata"]["source_zone"] == "DMZ_PUBLIC"

    r_travel = client.get(
        "/api/protected/hr/directory",
        headers={"Authorization": f"Bearer {travel_tok}"},
    )
    assert r_travel.status_code == 403

    # 1. DMZ / external IP cannot spoof LoginRequest.source_zone="ADMIN_CORE" or X-Source-Zone="ADMIN_CORE"
    dmz_tok, dmz_sid, _ = _login_and_maybe_mfa(
        client,
        "alice_admin",
        "AdminPass2026!",
        ts=fake_now,
        ip="10.0.1.50",  # DMZ_PUBLIC subnet
        source_zone="ADMIN_CORE",  # Spoof attempt in login JSON
    )
    assert get_session(dmz_sid)["metadata"]["source_zone"] == "DMZ_PUBLIC"

    r_dmz_no_hdr = client.get(
        "/api/protected/admin/cluster-health",
        headers={"Authorization": f"Bearer {dmz_tok}"},
    )
    assert r_dmz_no_hdr.status_code == 403
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-006"

    r_dmz_spoof_hdr = client.get(
        "/api/protected/admin/cluster-health",
        headers={"Authorization": f"Bearer {dmz_tok}", "X-Source-Zone": "ADMIN_CORE"},
    )
    assert r_dmz_spoof_hdr.status_code == 403

    # 2. Corporate user cannot escalate to ADMIN_CORE via X-Source-Zone or /api/access/evaluate body
    fake_now += TOTP_PERIOD_SECONDS
    alice_tok, alice_sid, _ = _login_and_maybe_mfa(
        client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.61"
    )
    assert get_session(alice_sid)["metadata"]["source_zone"] == "USER_CORPORATE"

    r_escalate_hdr = client.get(
        "/api/protected/admin/cluster-health",
        headers={"Authorization": f"Bearer {alice_tok}", "X-Source-Zone": "ADMIN_CORE"},
    )
    assert r_escalate_hdr.status_code == 403
    assert main.AUDIT_LOGS[0]["policy_id"] == "SOURCE_ZONE_MISMATCH"

    r_escalate_eval = client.post(
        "/api/access/evaluate",
        headers={"Authorization": f"Bearer {alice_tok}"},
        json={
            "resource": "/api/protected/admin/cluster-health",
            "action": "GET",
            "source_zone": "ADMIN_CORE",
        },
    )
    assert r_escalate_eval.status_code == 200
    assert r_escalate_eval.json()["decision"] == "DENY"
    assert r_escalate_eval.json()["policy_id"] == "SOURCE_ZONE_MISMATCH"


def test_pdp_omitted_vs_explicit_actions():
    pdp = PolicyDecisionPoint()

    # Omitted action (None) on exact single-action POL-005 infers POST cleanly for legacy simulator callers
    omitted_step_up = pdp.evaluate(
        username="bob_finance",
        role="FINANCE",
        mfa_verified=False,
        trust_score=60.0,
        is_device_compliant=True,
        resource_path="/api/protected/finance/transfer",
        source_zone="USER_CORPORATE",
    )
    assert omitted_step_up["decision"] == "STEP_UP_MFA"

    # Explicit correct action POST passes when trust & MFA satisfied
    explicit_post = pdp.evaluate(
        username="bob_finance",
        role="FINANCE",
        mfa_verified=True,
        trust_score=95.0,
        is_device_compliant=True,
        resource_path="/api/protected/finance/transfer",
        action="POST",
        source_zone="USER_CORPORATE",
    )
    assert explicit_post["decision"] == "ALLOW"

    # Explicit incorrect action GET on POL-005 remains strictly denied
    explicit_get = pdp.evaluate(
        username="bob_finance",
        role="FINANCE",
        mfa_verified=True,
        trust_score=95.0,
        is_device_compliant=True,
        resource_path="/api/protected/finance/transfer",
        action="GET",
        source_zone="USER_CORPORATE",
    )
    assert explicit_get["decision"] == "DENY"

    # Ambiguous multi-action policy denies when action is omitted
    pdp.add_policy(
        {
            "id": "POL-MULTI",
            "resource": "/api/protected/multi",
            "zone": "HR_ZONE",
            "allowed_actions": ["GET", "POST"],
            "min_trust": 50,
            "required_roles": ["EMPLOYEE"],
            "require_mfa": False,
            "require_compliant_device": False,
        }
    )
    omitted_multi = pdp.evaluate(
        username="dave_dev",
        role="EMPLOYEE",
        mfa_verified=True,
        trust_score=90.0,
        is_device_compliant=True,
        resource_path="/api/protected/multi",
        source_zone="USER_CORPORATE",
    )
    assert omitted_multi["decision"] == "DENY"
