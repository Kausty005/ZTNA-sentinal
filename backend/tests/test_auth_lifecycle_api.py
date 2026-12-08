"""
Integration tests for Member 1 Phase 2 Step 3:
FastAPI authentication, session binding, MFA enrollment/confirmation, verification, and logout.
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
from app.auth.tokens import ACTIVE_SESSIONS, get_session, revoke_session, update_session_trust  # noqa: E402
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


def _login(client: TestClient, username: str, password: str, ip: str = "10.0.2.45"):
    return client.post(
        "/api/auth/login",
        json={
            "username": username,
            "password": password,
            "source_ip": ip,
            "country": "United States",
        },
    )


def test_mfa_verify_requires_valid_bearer_token(client):
    r_missing = client.post("/api/auth/mfa/verify", json={"mfa_code": "123456"})
    assert r_missing.status_code == 401

    r_bad = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": "Bearer invalid.jwt.token"},
        json={"mfa_code": "123456"},
    )
    assert r_bad.status_code == 401


def test_mfa_verify_rejects_username_substitution_and_session_mismatch(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    alice_enroll = IdentityProvider.enroll_mfa("alice_admin")
    code = _totp(alice_enroll["secret"], fake_now)

    login_alice = _login(client, "alice_admin", "AdminPass2026!", ip="10.0.2.10").json()
    login_carol = _login(client, "carol_hr", "HRPass2026!", ip="10.0.2.11").json()

    alice_token = login_alice["token"]["access_token"]
    alice_sid = login_alice["token"]["session_id"]
    carol_token = login_carol["token"]["access_token"]
    carol_sid = login_carol["token"]["session_id"]

    # Carol's token trying to verify Alice's session or substitute Alice's username
    r_cross_user = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {carol_token}"},
        json={"username": "alice_admin", "mfa_code": code, "session_id": alice_sid},
    )
    assert r_cross_user.status_code == 403

    # Alice substituting Carol's username in body
    r_sub = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {alice_token}"},
        json={"username": "carol_hr", "mfa_code": code, "session_id": alice_sid},
    )
    assert r_sub.status_code == 403

    # Alice passing Carol's session_id in body
    r_sid = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {alice_token}"},
        json={"username": "alice_admin", "mfa_code": code, "session_id": carol_sid},
    )
    assert r_sid.status_code == 403
    assert get_session(alice_sid)["status"] == "STEP_UP_REQUIRED"


def test_device_id_header_mismatch_rejected(client):
    login_carol = _login(client, "carol_hr", "HRPass2026!").json()
    carol_token = login_carol["token"]["access_token"]

    # Matching X-Device-Id succeeds
    ok = client.get(
        "/api/protected/hr/directory",
        headers={
            "Authorization": f"Bearer {carol_token}",
            "X-Device-Id": "DEV-CORP-WIN-03",
        },
    )
    assert ok.status_code == 200

    # Mismatched X-Device-Id fails across protected and auth lifecycle routes
    bad_workload = client.get(
        "/api/protected/hr/directory",
        headers={
            "Authorization": f"Bearer {carol_token}",
            "X-Device-Id": "DEV-ROGUE-SPOOFED",
        },
    )
    assert bad_workload.status_code == 403

    bad_logout = client.post(
        "/api/auth/logout",
        headers={
            "Authorization": f"Bearer {carol_token}",
            "X-Device-Id": "DEV-ROGUE-SPOOFED",
        },
    )
    assert bad_logout.status_code == 403


def test_expired_revoked_quarantined_and_superseded_sessions_rejected(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    bob_enroll = IdentityProvider.enroll_mfa("bob_finance")

    # 1. Superseded token after MFA verification
    login_bob = _login(client, "bob_finance", "FinancePass2026!").json()
    pre_mfa_token = login_bob["token"]["access_token"]
    bob_sid = login_bob["token"]["session_id"]

    verify_res = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {pre_mfa_token}"},
        json={"mfa_code": _totp(bob_enroll["secret"], fake_now)},
    )
    assert verify_res.status_code == 200
    upgraded_token = verify_res.json()["access_token"]

    # Pre-MFA token is now superseded (jti rotated)
    r_superseded = client.get(
        "/api/protected/finance/accounts",
        headers={"Authorization": f"Bearer {pre_mfa_token}"},
    )
    assert r_superseded.status_code == 401

    # Upgraded token works
    r_ok = client.get(
        "/api/protected/finance/accounts",
        headers={"Authorization": f"Bearer {upgraded_token}"},
    )
    assert r_ok.status_code == 200

    # 2. Quarantined session
    update_session_trust(bob_sid, 20.0, status="QUARANTINED")
    r_quar = client.get(
        "/api/protected/finance/accounts",
        headers={"Authorization": f"Bearer {upgraded_token}"},
    )
    assert r_quar.status_code == 403
    r_quar_mfa = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {upgraded_token}"},
        json={"mfa_code": _totp(bob_enroll["secret"], fake_now + 30)},
    )
    assert r_quar_mfa.status_code == 403

    # 3. Revoked session
    revoke_session(bob_sid, reason="ADMIN_REVOCATION")
    r_rev = client.get(
        "/api/protected/finance/accounts",
        headers={"Authorization": f"Bearer {upgraded_token}"},
    )
    assert r_rev.status_code == 401

    # 4. Expired session (idle timeout)
    login_carol = _login(client, "carol_hr", "HRPass2026!").json()
    carol_token = login_carol["token"]["access_token"]
    fake_now += 45 * 60
    r_exp = client.get(
        "/api/protected/hr/directory",
        headers={"Authorization": f"Bearer {carol_token}"},
    )
    assert r_exp.status_code == 401


def test_mfa_login_creates_step_up_blocks_workloads_and_activates_once(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    bob_enroll = IdentityProvider.enroll_mfa("bob_finance")

    login_res = _login(client, "bob_finance", "FinancePass2026!")
    assert login_res.status_code == 200
    body = login_res.json()
    assert body["mfa_required"] is True
    assert body["session_status"] == "STEP_UP_REQUIRED"

    token = body["token"]["access_token"]
    sid = body["token"]["session_id"]
    initial_trust = get_session(sid)["current_trust_score"]

    # Protected workloads denied while in STEP_UP_REQUIRED
    assert (
        client.get("/api/protected/finance/accounts", headers={"Authorization": f"Bearer {token}"}).status_code
        == 403
    )
    assert (
        client.post(
            "/api/access/evaluate",
            headers={"Authorization": f"Bearer {token}"},
            json={"resource": "/api/protected/finance/accounts"},
        ).status_code
        == 403
    )

    # Incorrect TOTP leaves session in STEP_UP_REQUIRED and trust unchanged
    bad_mfa = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {token}"},
        json={"mfa_code": "000000"},
    )
    assert bad_mfa.status_code == 401
    assert get_session(sid)["status"] == "STEP_UP_REQUIRED"
    assert get_session(sid)["current_trust_score"] == initial_trust

    # Correct TOTP activates session and elevates trust once
    good_code_1 = _totp(bob_enroll["secret"], fake_now)
    ok_mfa_1 = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {token}"},
        json={"mfa_code": good_code_1},
    )
    assert ok_mfa_1.status_code == 200
    mfa_data_1 = ok_mfa_1.json()
    assert mfa_data_1["session_status"] == "ACTIVE"
    assert mfa_data_1["mfa_elevation_applied"] is True
    expected_elevated = min(100.0, initial_trust + 15.0)
    assert mfa_data_1["elevated_trust_score"] == expected_elevated
    assert get_session(sid)["last_mfa_at"] == fake_now

    upgraded_token = mfa_data_1["access_token"]

    # Protected workload succeeds now
    acct_res = client.get(
        "/api/protected/finance/accounts",
        headers={"Authorization": f"Bearer {upgraded_token}"},
    )
    assert acct_res.status_code == 200

    # Second MFA verification in next 30s step does NOT stack another +15.0 boost
    fake_now += TOTP_PERIOD_SECONDS
    good_code_2 = _totp(bob_enroll["secret"], fake_now)
    ok_mfa_2 = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {upgraded_token}"},
        json={"mfa_code": good_code_2},
    )
    assert ok_mfa_2.status_code == 200
    mfa_data_2 = ok_mfa_2.json()
    assert mfa_data_2["mfa_elevation_applied"] is False
    assert mfa_data_2["elevated_trust_score"] == expected_elevated


def test_revoked_session_cannot_be_reactivated_by_mfa(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    alice_enroll = IdentityProvider.enroll_mfa("alice_admin")
    login_data = _login(client, "alice_admin", "AdminPass2026!").json()
    token = login_data["token"]["access_token"]
    sid = login_data["token"]["session_id"]

    revoke_session(sid, reason="SECURITY_INCIDENT")

    res = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {token}"},
        json={"mfa_code": _totp(alice_enroll["secret"], fake_now)},
    )
    assert res.status_code == 401
    assert get_session(sid)["status"] == "REVOKED"


def test_mfa_enrollment_pending_confirmation_and_no_silent_rotation(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # Unauthenticated enrollment is rejected
    assert client.post("/api/auth/mfa/enroll").status_code == 401

    # Carol (MFA initially disabled) logs in and begins enrollment
    login_carol = _login(client, "carol_hr", "HRPass2026!").json()
    assert login_carol["mfa_required"] is False
    assert login_carol["session_status"] == "ACTIVE"
    carol_token = login_carol["token"]["access_token"]

    enroll_res = client.post(
        "/api/auth/mfa/enroll",
        headers={"Authorization": f"Bearer {carol_token}"},
    )
    assert enroll_res.status_code == 200
    assert enroll_res.headers.get("cache-control") == "no-store"
    enroll_body = enroll_res.json()
    assert enroll_body["status"] == "pending_confirmation"
    assert enroll_body["username"] == "carol_hr"
    assert "otpauth://totp/" in enroll_body["provisioning_uri"]
    pending_secret = enroll_body["secret"]

    # Pending secret is NOT active yet and NOT exposed via self-service profile or list_users
    assert USERS_DB["carol_hr"]["mfa_enabled"] is False
    carol_profile = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {carol_token}"},
    ).json()
    assert "mfa_secret" not in carol_profile
    assert "pending_mfa_secret" not in carol_profile
    assert carol_profile["mfa_enabled"] is False
    users_list = IdentityProvider.list_users()
    carol_row = next(u for u in users_list if u["username"] == "carol_hr")
    assert "mfa_secret" not in carol_row
    assert "pending_mfa_secret" not in carol_row
    assert carol_row["mfa_enabled"] is False

    # Calling /api/auth/mfa/verify before confirmation fails
    pending_code = _totp(pending_secret, fake_now)
    pre_confirm_verify = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {carol_token}"},
        json={"mfa_code": pending_code},
    )
    assert pre_confirm_verify.status_code == 401

    # Invalid confirmation code does NOT activate secret
    bad_confirm = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {carol_token}"},
        json={"mfa_code": "000000"},
    )
    assert bad_confirm.status_code == 401
    assert USERS_DB["carol_hr"]["mfa_enabled"] is False

    # Valid confirmation activates the pending secret
    ok_confirm = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {carol_token}"},
        json={"mfa_code": pending_code},
    )
    assert ok_confirm.status_code == 200
    assert ok_confirm.headers.get("cache-control") == "no-store"
    assert USERS_DB["carol_hr"]["mfa_enabled"] is True
    assert USERS_DB["carol_hr"]["mfa_secret"] == pending_secret
    assert USERS_DB["carol_hr"]["pending_mfa_secret"] is None

    # Re-enrolling an already enrolled user returns 409 Conflict (no silent rotation)
    re_enroll = client.post(
        "/api/auth/mfa/enroll",
        headers={"Authorization": f"Bearer {carol_token}"},
    )
    assert re_enroll.status_code == 409
    assert USERS_DB["carol_hr"]["mfa_secret"] == pending_secret

    # Subsequent login now requires Step-Up MFA and accepts next step code from confirmed secret
    login_2 = _login(client, "carol_hr", "HRPass2026!").json()
    assert login_2["mfa_required"] is True
    assert login_2["session_status"] == "STEP_UP_REQUIRED"
    fake_now += TOTP_PERIOD_SECONDS
    verify_2 = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {login_2['token']['access_token']}"},
        json={"mfa_code": _totp(pending_secret, fake_now)},
    )
    assert verify_2.status_code == 200
    assert verify_2.json()["session_status"] == "ACTIVE"


def test_logout_revokes_only_current_session_and_invalidates_token(client):
    sess_1 = _login(client, "carol_hr", "HRPass2026!", ip="10.0.2.20").json()
    sess_2 = _login(client, "carol_hr", "HRPass2026!", ip="10.0.2.21").json()

    token_1 = sess_1["token"]["access_token"]
    sid_1 = sess_1["token"]["session_id"]
    token_2 = sess_2["token"]["access_token"]
    sid_2 = sess_2["token"]["session_id"]

    # Logout session 1
    out_res = client.post(
        "/api/auth/logout",
        headers={"Authorization": f"Bearer {token_1}"},
    )
    assert out_res.status_code == 200
    assert out_res.json()["session_status"] == "REVOKED"
    assert get_session(sid_1)["status"] == "REVOKED"

    # Token 1 is immediately unusable on protected routes and repeated logout
    assert (
        client.get("/api/protected/hr/directory", headers={"Authorization": f"Bearer {token_1}"}).status_code
        == 401
    )
    assert (
        client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token_1}"}).status_code
        == 401
    )
    assert get_session(sid_1)["status"] == "REVOKED"

    # Unrelated session 2 for the same user remains ACTIVE and usable
    assert get_session(sid_2)["status"] == "ACTIVE"
    assert (
        client.get("/api/protected/hr/directory", headers={"Authorization": f"Bearer {token_2}"}).status_code
        == 200
    )



def test_step_up_token_cannot_enroll_or_replace_mfa(client):
    # Pre-MFA STEP_UP_REQUIRED token must be rejected from /api/auth/mfa/enroll and /confirm
    login_alice = _login(client, "alice_admin", "AdminPass2026!").json()
    assert login_alice["session_status"] == "STEP_UP_REQUIRED"
    step_up_token = login_alice["token"]["access_token"]

    r_enroll = client.post(
        "/api/auth/mfa/enroll",
        headers={"Authorization": f"Bearer {step_up_token}"},
    )
    assert r_enroll.status_code == 403

    r_confirm = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {step_up_token}"},
        json={"mfa_code": "123456"},
    )
    assert r_confirm.status_code == 403
    assert USERS_DB["alice_admin"]["pending_mfa_secret"] is None


def test_pending_enrollment_is_session_bound_and_cannot_be_confirmed_twice(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    sess_1 = _login(client, "carol_hr", "HRPass2026!", ip="10.0.2.30").json()
    sess_2 = _login(client, "carol_hr", "HRPass2026!", ip="10.0.2.31").json()
    tok_1 = sess_1["token"]["access_token"]
    tok_2 = sess_2["token"]["access_token"]

    enroll_1 = client.post("/api/auth/mfa/enroll", headers={"Authorization": f"Bearer {tok_1}"})
    assert enroll_1.status_code == 200
    pending_secret = enroll_1.json()["secret"]
    code = _totp(pending_secret, fake_now)

    # Another session of the same user cannot overwrite or hijack the active pending enrollment
    overwrite_attempt = client.post("/api/auth/mfa/enroll", headers={"Authorization": f"Bearer {tok_2}"})
    assert overwrite_attempt.status_code == 409

    hijack_confirm = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {tok_2}"},
        json={"mfa_code": code},
    )
    assert hijack_confirm.status_code == 403
    assert USERS_DB["carol_hr"]["mfa_enabled"] is False
    assert USERS_DB["carol_hr"]["pending_mfa_secret"] == pending_secret

    # Initiating session confirms cleanly
    ok_confirm = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {tok_1}"},
        json={"mfa_code": code},
    )
    assert ok_confirm.status_code == 200
    assert USERS_DB["carol_hr"]["mfa_secret"] == pending_secret

    # Repeated confirmation cannot re-run or alter active secret
    fake_now += TOTP_PERIOD_SECONDS
    repeat_confirm = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {tok_1}"},
        json={"mfa_code": _totp(pending_secret, fake_now)},
    )
    assert repeat_confirm.status_code == 409
    assert USERS_DB["carol_hr"]["mfa_secret"] == pending_secret

    # Audit logs must never contain the secret or provisioning URI
    audit_blob = repr(main.AUDIT_LOGS)
    assert pending_secret not in audit_blob
    assert "otpauth://" not in audit_blob


def test_pending_enrollment_expiry(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    sess_1 = _login(client, "dave_dev", "DevPass2026!", ip="10.0.2.40").json()
    sess_2 = _login(client, "dave_dev", "DevPass2026!", ip="10.0.2.41").json()
    tok_1 = sess_1["token"]["access_token"]
    tok_2 = sess_2["token"]["access_token"]

    enroll_1 = client.post("/api/auth/mfa/enroll", headers={"Authorization": f"Bearer {tok_1}"})
    assert enroll_1.status_code == 200
    pending_secret = enroll_1.json()["secret"]

    # Advance past 300s pending enrollment TTL while keeping session alive
    fake_now += idp.PENDING_MFA_ENROLLMENT_TTL_SECONDS + 5
    tokens.touch_session_activity(sess_1["token"]["session_id"])
    tokens.touch_session_activity(sess_2["token"]["session_id"])

    expired_confirm = client.post(
        "/api/auth/mfa/enroll/confirm",
        headers={"Authorization": f"Bearer {tok_1}"},
        json={"mfa_code": _totp(pending_secret, fake_now)},
    )
    assert expired_confirm.status_code == 400
    assert USERS_DB["dave_dev"]["mfa_enabled"] is False
    assert USERS_DB["dave_dev"]["pending_mfa_secret"] is None

    # Once expired, another session can start a fresh enrollment
    enroll_2 = client.post("/api/auth/mfa/enroll", headers={"Authorization": f"Bearer {tok_2}"})
    assert enroll_2.status_code == 200


def test_replayed_totp_code_cannot_elevate_different_session(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    bob_enroll = IdentityProvider.enroll_mfa("bob_finance")
    code = _totp(bob_enroll["secret"], fake_now)

    sess_1 = _login(client, "bob_finance", "FinancePass2026!", ip="10.0.2.50").json()
    sess_2 = _login(client, "bob_finance", "FinancePass2026!", ip="10.0.2.51").json()

    tok_1 = sess_1["token"]["access_token"]
    tok_2 = sess_2["token"]["access_token"]
    sid_2 = sess_2["token"]["session_id"]
    initial_trust_2 = get_session(sid_2)["current_trust_score"]

    # Session 1 consumes the TOTP code
    r1 = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {tok_1}"},
        json={"mfa_code": code},
    )
    assert r1.status_code == 200

    # Replaying the exact same code on Session 2 in the same 30s window is rejected
    r2 = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {tok_2}"},
        json={"mfa_code": code},
    )
    assert r2.status_code == 401
    assert get_session(sid_2)["status"] == "STEP_UP_REQUIRED"
    assert get_session(sid_2)["current_trust_score"] == initial_trust_2


def test_failed_token_rotation_does_not_activate_or_elevate_session(client, monkeypatch):
    fake_now = time.time()
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    bob_enroll = IdentityProvider.enroll_mfa("bob_finance")
    login_bob = _login(client, "bob_finance", "FinancePass2026!").json()
    token = login_bob["token"]["access_token"]
    sid = login_bob["token"]["session_id"]
    session_before = copy.deepcopy(get_session(sid))

    def boom(*args, **kwargs):
        raise RuntimeError("simulated signing failure")

    monkeypatch.setattr(tokens.jwt, "encode", boom)

    res = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {token}"},
        json={"mfa_code": _totp(bob_enroll["secret"], fake_now)},
    )
    assert res.status_code == 500

    session_after = get_session(sid)
    assert session_after["status"] == "STEP_UP_REQUIRED"
    assert session_after["mfa_verified"] is False
    assert session_after["mfa_elevation_applied"] is False
    assert session_after["last_mfa_at"] is None
    assert session_after["current_trust_score"] == session_before["current_trust_score"]
    assert session_after["active_jti"] == session_before["active_jti"]
