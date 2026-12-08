"""
Unit and integration tests for Member 1 Phase 3 Step 2:
Administrative API Authorization, Policy Management Validation, and Session Privacy.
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
    revoke_session,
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


def _login_user(
    client: TestClient,
    username: str,
    password: str,
    *,
    ts: float,
    ip: str = "10.0.2.45",
    device_telemetry: dict | None = None,
    verify_mfa: bool = True,
):
    payload = {
        "username": username,
        "password": password,
        "source_ip": ip,
        "country": "United States",
    }
    if device_telemetry is not None:
        payload["device_telemetry"] = device_telemetry

    res = client.post("/api/auth/login", json=payload)
    assert res.status_code == 200, res.text
    data = res.json()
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
    return token, sid


def _sample_custom_policy(pol_id: str = "POL-901", resource: str = "/api/protected/research/vault") -> dict:
    return {
        "id": pol_id,
        "resource": resource,
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET", "POST"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 85,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "description": "R&D Intellectual Property Vault",
    }


def test_unauthenticated_and_non_admin_policy_access_denied_and_audited(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # 1. Unauthenticated requests rejected and audited
    assert client.get("/api/policies").status_code == 401
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert main.AUDIT_LOGS[0]["resource"] == "/api/policies"

    assert client.post("/api/policies", json=_sample_custom_policy()).status_code == 401
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"

    # 2. Non-admin authenticated user (Bob Finance with MFA) cannot list, create, update, or delete policies
    IdentityProvider.enroll_mfa("bob_finance")
    bob_tok, bob_sid = _login_user(client, "bob_finance", "FinancePass2026!", ts=fake_now)

    r_list = client.get("/api/policies", headers={"Authorization": f"Bearer {bob_tok}"})
    assert r_list.status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert main.AUDIT_LOGS[0]["session_id"] == bob_sid
    assert main.AUDIT_LOGS[0]["username"] == "bob_finance"

    r_create = client.post(
        "/api/policies",
        headers={"Authorization": f"Bearer {bob_tok}"},
        json=_sample_custom_policy(),
    )
    assert r_create.status_code == 403

    r_put = client.put(
        "/api/policies/POL-004",
        headers={"Authorization": f"Bearer {bob_tok}"},
        json={"min_trust": 10},
    )
    assert r_put.status_code == 403

    r_del = client.delete(
        "/api/policies/POL-004",
        headers={"Authorization": f"Bearer {bob_tok}"},
    )
    assert r_del.status_code == 403


def test_admin_without_mfa_low_trust_or_noncompliant_posture_denied(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")

    # 1. Admin in STEP_UP_REQUIRED (no MFA yet) cannot access policy or session admin APIs
    stepup_tok, _ = _login_user(
        client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10", verify_mfa=False
    )
    assert client.get("/api/policies", headers={"Authorization": f"Bearer {stepup_tok}"}).status_code == 403
    assert client.get("/api/auth/sessions", headers={"Authorization": f"Bearer {stepup_tok}"}).status_code == 403

    # Also test an ACTIVE session whose mfa_verified is False (simulating MFA-disabled admin token)
    no_mfa_active_tok = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=False,
        metadata={
            "source_zone": "USER_CORPORATE",
            "device_telemetry": {"device_id": "DEV-CORP-MAC-01"},
        },
    )["access_token"]
    assert client.get("/api/policies", headers={"Authorization": f"Bearer {no_mfa_active_tok}"}).status_code == 403

    # 2. Admin with MFA but insufficient trust (< 90) is denied
    fake_now += TOTP_PERIOD_SECONDS
    alice_tok, alice_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.11")
    update_session_trust(alice_sid, 84.0)
    r_low_trust = client.get("/api/policies", headers={"Authorization": f"Bearer {alice_tok}"})
    assert r_low_trust.status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"

    # 3. Admin with MFA but noncompliant device posture is denied
    fake_now += TOTP_PERIOD_SECONDS
    bad_tok, _ = _login_user(
        client,
        "alice_admin",
        "AdminPass2026!",
        ts=fake_now,
        ip="10.0.2.12",
        device_telemetry={
            "device_id": "DEV-CORP-MAC-01",
            "disk_encrypted": False,
            "antivirus_active": False,
        },
    )
    assert client.get("/api/policies", headers={"Authorization": f"Bearer {bad_tok}"}).status_code == 403
    assert client.get("/api/auth/sessions", headers={"Authorization": f"Bearer {bad_tok}"}).status_code == 403


def test_authorized_policy_crud_and_audit_logging(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    alice_tok, alice_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now)

    # List policies
    r_list = client.get("/api/policies", headers={"Authorization": f"Bearer {alice_tok}"})
    assert r_list.status_code == 200
    assert len(r_list.json()) >= 9

    # Mutating returned list does not affect PDP internals
    r_list.json()[0]["min_trust"] = 0
    assert main.pdp_engine.get_policy_by_id("POL-005")["min_trust"] == 88

    # Create custom policy
    custom = _sample_custom_policy()
    r_create = client.post(
        "/api/policies",
        headers={"Authorization": f"Bearer {alice_tok}"},
        json=custom,
    )
    assert r_create.status_code == 200
    assert r_create.json()["policy"]["id"] == "POL-901"
    assert main.AUDIT_LOGS[0]["decision"] == "ALLOW"
    assert main.AUDIT_LOGS[0]["session_id"] == alice_sid
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-901"
    assert "CREATE_POLICY" in main.AUDIT_LOGS[0]["reason"]

    # Update custom policy
    r_update = client.put(
        "/api/policies/POL-901",
        headers={"Authorization": f"Bearer {alice_tok}"},
        json={"min_trust": 92},
    )
    assert r_update.status_code == 200
    assert r_update.json()["policy"]["min_trust"] == 92
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-901"

    # Delete custom policy
    r_del = client.delete(
        "/api/policies/POL-901",
        headers={"Authorization": f"Bearer {alice_tok}"},
    )
    assert r_del.status_code == 200
    assert main.pdp_engine.get_policy_by_id("POL-901") is None


def test_duplicate_policy_id_and_invalid_policy_inputs_rejected(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    alice_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now)

    # Duplicate policy ID -> 409 Conflict
    dup = _sample_custom_policy(pol_id="POL-005", resource="/api/protected/new/endpoint")
    r_dup = client.post("/api/policies", headers={"Authorization": f"Bearer {alice_tok}"}, json=dup)
    assert r_dup.status_code == 409
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"

    invalid_cases = [
        {**_sample_custom_policy("POL-910"), "effect": "PERMIT"},
        {**_sample_custom_policy("POL-911"), "required_roles": ["SUPERUSER"]},
        {**_sample_custom_policy("POL-912"), "allowed_actions": ["TRACE"]},
        {**_sample_custom_policy("POL-913"), "zone": "UNKNOWN_ZONE"},
        {**_sample_custom_policy("POL-914"), "min_trust": 150},
        {**_sample_custom_policy("POL-915"), "min_trust": -5},
        {**_sample_custom_policy("POL-916"), "resource": "/api/*"},
        {**_sample_custom_policy("POL-917"), "resource": "/api/protected/../secret"},
        {**_sample_custom_policy("POL-918"), "unexpected_field": True},
        {**_sample_custom_policy("POL-919"), "required_roles": ["*"], "zone": "FINANCE_ZONE"},
    ]
    for bad in invalid_cases:
        res = client.post("/api/policies", headers={"Authorization": f"Bearer {alice_tok}"}, json=bad)
        assert res.status_code == 400, (bad, res.text)
        assert main.AUDIT_LOGS[0]["decision"] == "DENY"


def test_cannot_weaken_or_delete_mandatory_policies_and_deny_precedence(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    alice_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now)

    # Attempts to weaken mandatory POL-005 must return 403
    weaken_attempts = [
        {"min_trust": 50},
        {"require_mfa": False},
        {"require_compliant_device": False},
        {"required_roles": ["FINANCE", "ADMIN", "EMPLOYEE"]},
        {"allowed_actions": ["GET", "POST"]},
        {"allowed_source_zones": ["DMZ_PUBLIC", "USER_CORPORATE"]},
        {"zone": "DMZ_PUBLIC"},
    ]
    for patch in weaken_attempts:
        res = client.put(
            "/api/policies/POL-005",
            headers={"Authorization": f"Bearer {alice_tok}"},
            json=patch,
        )
        assert res.status_code == 403, (patch, res.text)
        assert main.AUDIT_LOGS[0]["decision"] == "DENY"
        assert main.AUDIT_LOGS[0]["policy_id"] == "POL-005"

    # Cannot delete mandatory policy
    r_del = client.delete("/api/policies/POL-006", headers={"Authorization": f"Bearer {alice_tok}"})
    assert r_del.status_code == 403
    assert main.pdp_engine.get_policy_by_id("POL-006") is not None

    # Explicit DENY cannot be bypassed by policy ordering or ADMIN privileges
    pdp = PolicyDecisionPoint(
        custom_policies=[
            {
                "id": "POL-ALLOW-FIRST",
                "resource": "/api/protected/secret/vault",
                "zone": "ADMIN_CORE",
                "effect": "ALLOW",
                "allowed_actions": ["GET"],
                "min_trust": 50,
                "required_roles": ["ADMIN"],
                "require_mfa": False,
                "require_compliant_device": False,
            },
            {
                "id": "POL-DENY-SECOND",
                "resource": "/api/protected/secret/*",
                "zone": "ADMIN_CORE",
                "effect": "DENY",
                "allowed_actions": ["GET"],
                "min_trust": 100,
                "required_roles": ["ADMIN"],
                "require_mfa": True,
                "require_compliant_device": True,
            },
        ]
    )
    decision = pdp.evaluate(
        username="alice_admin",
        role="ADMIN",
        mfa_verified=True,
        trust_score=100.0,
        is_device_compliant=True,
        resource_path="/api/protected/secret/vault",
        action="GET",
        source_zone="ADMIN_CORE",
    )
    assert decision["decision"] == "DENY"
    assert decision["policy_id"] == "POL-DENY-SECOND"


def test_session_administration_authorization_privacy_and_history(client, monkeypatch):
    fake_now = time.time() - 120.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    IdentityProvider.enroll_mfa("bob_finance")

    # Create active, revoked, and expired sessions across users
    alice_tok, alice_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    bob_tok, bob_sid = _login_user(client, "bob_finance", "FinancePass2026!", ts=fake_now, ip="10.0.2.20")
    carol_tok, carol_sid = _login_user(client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.30")
    revoke_session(carol_sid, reason="USER_LOGOUT")

    # Unauthorized enumeration rejected (unauthenticated and non-admin)
    assert client.get("/api/auth/sessions").status_code == 401
    assert client.get("/api/auth/sessions", headers={"Authorization": f"Bearer {bob_tok}"}).status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert main.AUDIT_LOGS[0]["username"] == "bob_finance"

    # Authorized admin session listing succeeds and includes revoked history without leaking secrets
    r_sess = client.get("/api/auth/sessions", headers={"Authorization": f"Bearer {alice_tok}"})
    assert r_sess.status_code == 200
    sessions_list = r_sess.json()
    by_id = {s["session_id"]: s for s in sessions_list}

    assert alice_sid in by_id
    assert bob_sid in by_id
    assert carol_sid in by_id
    assert by_id[carol_sid]["status"] == "REVOKED"
    assert by_id[carol_sid]["revocation_reason"] == "USER_LOGOUT"
    assert by_id[carol_sid]["revoked_at"] is not None

    # Active-only filter excludes REVOKED
    r_active_only = client.get(
        "/api/auth/sessions?include_inactive=false",
        headers={"Authorization": f"Bearer {alice_tok}"},
    )
    assert r_active_only.status_code == 200
    active_ids = {s["session_id"] for s in r_active_only.json()}
    assert carol_sid not in active_ids
    assert alice_sid in active_ids

    # Ensure zero leakage of tokens, JTIs, secrets, hashes, or TOTP steps
    serialized = repr(sessions_list) + repr(main.AUDIT_LOGS)
    for forbidden_key in (
        "active_jti",
        "used_totp_steps",
        "mfa_secret",
        "pending_mfa_secret",
        "password_hash",
    ):
        assert forbidden_key not in serialized
    assert alice_tok not in serialized
    assert bob_tok not in serialized
    assert USERS_DB["alice_admin"]["mfa_secret"] not in serialized
    assert USERS_DB["bob_finance"]["mfa_secret"] not in serialized
