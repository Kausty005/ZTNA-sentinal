"""
Unit and integration tests for Member 1 Phase 3 Step 3:
User Directory Security, Self-Service Profile Isolation, and Authentication Surface Hygiene.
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

from app import config, main  # noqa: E402
from app.auth import idp, tokens  # noqa: E402
from app.auth.idp import TOTP_PERIOD_SECONDS, USERS_DB, IdentityProvider  # noqa: E402
from app.auth.tokens import (  # noqa: E402
    ACTIVE_SESSIONS,
    create_access_token,
    revoke_session,
    update_session_trust,
)
from app.siem.detector import siem_detector  # noqa: E402

ALLOWED_PUBLIC_PROFILE_KEYS = {
    "username",
    "name",
    "role",
    "department",
    "clearance_level",
    "mfa_enabled",
    "assigned_device_id",
}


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
    return token, sid, data


def test_unauthenticated_and_non_admin_user_directory_access_denied(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # Unauthenticated request rejected & audited
    r_unauth = client.get("/api/auth/users")
    assert r_unauth.status_code == 401
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert main.AUDIT_LOGS[0]["resource"] == "/api/auth/users"

    # Authenticated non-admins (with MFA or without) rejected & audited
    IdentityProvider.enroll_mfa("bob_finance")
    bob_tok, bob_sid, _ = _login_user(client, "bob_finance", "FinancePass2026!", ts=fake_now, ip="10.0.2.10")
    r_bob = client.get("/api/auth/users", headers={"Authorization": f"Bearer {bob_tok}"})
    assert r_bob.status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"
    assert main.AUDIT_LOGS[0]["session_id"] == bob_sid

    carol_tok, _, _ = _login_user(client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.11")
    assert client.get("/api/auth/users", headers={"Authorization": f"Bearer {carol_tok}"}).status_code == 403


def test_admin_without_mfa_low_trust_bad_posture_or_ineligible_session_denied(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")

    # 1. STEP_UP_REQUIRED admin token
    stepup_tok, _, _ = _login_user(
        client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.20", verify_mfa=False
    )
    assert client.get("/api/auth/users", headers={"Authorization": f"Bearer {stepup_tok}"}).status_code == 403
    assert main.AUDIT_LOGS[0]["decision"] == "DENY"

    # 2. ACTIVE admin token with mfa_verified=False
    no_mfa_tok = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=False,
        metadata={"source_zone": "USER_CORPORATE", "device_telemetry": {"device_id": "DEV-CORP-MAC-01"}},
    )["access_token"]
    assert client.get("/api/auth/users", headers={"Authorization": f"Bearer {no_mfa_tok}"}).status_code == 403

    # 3. Insufficient trust (< 90)
    fake_now += TOTP_PERIOD_SECONDS
    alice_tok, alice_sid, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.21")
    update_session_trust(alice_sid, 80.0)
    assert client.get("/api/auth/users", headers={"Authorization": f"Bearer {alice_tok}"}).status_code == 403

    # 4. Revoked / quarantined / superseded session
    revoke_session(alice_sid, reason="ADMIN_REVOCATION")
    assert client.get("/api/auth/users", headers={"Authorization": f"Bearer {alice_tok}"}).status_code == 401

    # 5. Noncompliant device posture
    fake_now += TOTP_PERIOD_SECONDS
    bad_tok, _, _ = _login_user(
        client,
        "alice_admin",
        "AdminPass2026!",
        ts=fake_now,
        ip="10.0.2.22",
        device_telemetry={
            "device_id": "DEV-CORP-MAC-01",
            "disk_encrypted": False,
            "antivirus_active": False,
        },
    )
    assert client.get("/api/auth/users", headers={"Authorization": f"Bearer {bad_tok}"}).status_code == 403


def test_authorized_admin_directory_allowlisted_fields_and_no_secrets(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")

    # Put dave_dev into locked state and carol_hr into pending MFA enrollment
    for _ in range(3):
        IdentityProvider.authenticate("dave_dev", "wrong_password")
    assert USERS_DB["dave_dev"]["locked_until"] > fake_now

    carol_tok, _, _ = _login_user(client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.30")
    enroll_res = client.post("/api/auth/mfa/enroll", headers={"Authorization": f"Bearer {carol_tok}"})
    assert enroll_res.status_code == 200
    carol_pending_secret = enroll_res.json()["secret"]

    alice_tok, alice_sid, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.31")
    r_users = client.get("/api/auth/users", headers={"Authorization": f"Bearer {alice_tok}"})
    assert r_users.status_code == 200
    rows = r_users.json()
    assert len(rows) == len(USERS_DB)
    assert main.AUDIT_LOGS[0]["decision"] == "ALLOW"
    assert main.AUDIT_LOGS[0]["session_id"] == alice_sid
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-ADM-004"

    # Strict allowlist check: no password hashes, MFA secrets, replay counters, or lockout internals
    for row in rows:
        assert set(row.keys()) == ALLOWED_PUBLIC_PROFILE_KEYS

    serialized = repr(rows)
    assert carol_pending_secret not in serialized
    assert USERS_DB["alice_admin"]["mfa_secret"] not in serialized
    assert USERS_DB["alice_admin"]["password_hash"] not in serialized
    for forbidden in ("locked", "locked_until", "failed_attempts", "password_hash", "mfa_secret", "last_totp_step"):
        assert forbidden not in serialized


def test_self_service_profile_isolation(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # Unauthenticated and STEP_UP_REQUIRED rejected
    assert client.get("/api/auth/me").status_code == 401

    IdentityProvider.enroll_mfa("bob_finance")
    stepup_tok, _, _ = _login_user(
        client, "bob_finance", "FinancePass2026!", ts=fake_now, ip="10.0.2.40", verify_mfa=False
    )
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {stepup_tok}"}).status_code == 403

    # Non-admin Carol gets ONLY her own allowlisted profile (even if passing query ?username=alice_admin)
    carol_tok, _, _ = _login_user(client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.41")
    r_me = client.get(
        "/api/auth/me?username=alice_admin",
        headers={"Authorization": f"Bearer {carol_tok}"},
    )
    assert r_me.status_code == 200
    profile = r_me.json()
    assert isinstance(profile, dict)
    assert profile["username"] == "carol_hr"
    assert set(profile.keys()) == ALLOWED_PUBLIC_PROFILE_KEYS

    # GUEST role denied by POL-USR-001
    mallory_tok, _, _ = _login_user(client, "mallory_attacker", "RoguePass2026!", ts=fake_now, ip="10.0.2.42")
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {mallory_tok}"}).status_code == 403


def test_auth_responses_and_audit_logs_do_not_leak_secrets_or_enumerate_users(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # Login failures return consistent external message without user enumeration or lockout leakage
    r_unknown = client.post(
        "/api/auth/login",
        json={"username": "no_such_user", "password": "BadPassword1!", "source_ip": "10.0.2.50"},
    )
    r_wrong = client.post(
        "/api/auth/login",
        json={"username": "carol_hr", "password": "BadPassword2!", "source_ip": "10.0.2.51"},
    )
    assert r_unknown.status_code == 401
    assert r_wrong.status_code == 401
    assert r_unknown.json()["detail"] == r_wrong.json()["detail"]

    # Carol enrolls and confirms MFA; Alice verifies MFA & accesses users; Bob logs out
    carol_tok, _, carol_login = _login_user(client, "carol_hr", "HRPass2026!", ts=fake_now, ip="10.0.2.52")
    enroll_resp = client.post("/api/auth/mfa/enroll", headers={"Authorization": f"Bearer {carol_tok}"}).json()
    carol_secret = enroll_resp["secret"]
    carol_code = _totp(carol_secret, fake_now)
    confirm_resp = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {carol_tok}"},
        json={"mfa_code": carol_code},
    ).json()

    IdentityProvider.enroll_mfa("alice_admin")
    alice_secret = USERS_DB["alice_admin"]["mfa_secret"]
    alice_code = _totp(alice_secret, fake_now)
    alice_pre_tok, _, alice_login = _login_user(
        client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.53", verify_mfa=False
    )
    mfa_verify_resp = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {alice_pre_tok}"},
        json={"mfa_code": alice_code},
    ).json()
    alice_tok = mfa_verify_resp["access_token"]
    logout_resp = client.post("/api/auth/logout", headers={"Authorization": f"Bearer {carol_tok}"}).json()

    # Check non-enrollment responses and audit logs for absence of secrets/credentials/hashes/codes
    non_enroll_surface = repr(
        {
            "carol_login": carol_login,
            "confirm_resp": confirm_resp,
            "alice_login": alice_login,
            "mfa_verify_resp": mfa_verify_resp,
            "logout_resp": logout_resp,
            "audit_logs": main.AUDIT_LOGS,
        }
    )
    for sensitive_value in (
        "HRPass2026!",
        "AdminPass2026!",
        "BadPassword1!",
        "BadPassword2!",
        carol_secret,
        alice_secret,
        carol_code,
        alice_code,
        config.JWT_SECRET_KEY,
        USERS_DB["carol_hr"]["password_hash"],
        USERS_DB["alice_admin"]["password_hash"],
    ):
        assert sensitive_value not in non_enroll_surface

    # Bearer tokens and otpauth URIs must not appear in audit logs
    audit_blob = repr(main.AUDIT_LOGS)
    for secret_str in (carol_tok, alice_pre_tok, alice_tok, "otpauth://", "Bearer "):
        assert secret_str not in audit_blob
