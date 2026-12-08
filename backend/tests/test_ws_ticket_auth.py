"""
Security and concurrency tests for Phase 4 Step 3A:
Secure WebSocket Ticket Authentication Foundation (`POL-WS-TICKET-001`,
atomic single-use ticket store, `POST /api/auth/ws-ticket`, and `consume_ws_ticket`).
"""
import base64
from concurrent.futures import ThreadPoolExecutor
import copy
import hashlib
import hmac
import logging
from pathlib import Path
import struct
import sys
import threading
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
    consume_ws_ticket,
    create_access_token,
    create_ws_ticket,
    revoke_session,
    rotate_session_token,
    update_session_trust,
)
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
    tokens._WS_TICKETS.clear()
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
    tokens._WS_TICKETS.clear()
    main.AUDIT_LOGS.clear()
    siem_detector.alerts.clear()
    siem_detector.login_attempts.clear()
    siem_detector.user_locations.clear()
    siem_detector.quarantined_ips.clear()
    siem_detector.quarantined_devices.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


def _login_admin(
    client: TestClient,
    *,
    ts: float,
    ip: str = "10.0.2.10",
    verify_mfa: bool = True,
    device_telemetry: dict | None = None,
):
    payload = {
        "username": "alice_admin",
        "password": "AdminPass2026!",
        "source_ip": ip,
        "country": "United States",
    }
    if device_telemetry is not None:
        payload["device_telemetry"] = device_telemetry

    login_res = client.post("/api/auth/login", json=payload)
    assert login_res.status_code == 200, login_res.text
    token = login_res.json()["token"]["access_token"]
    sid = login_res.json()["token"]["session_id"]

    if verify_mfa and login_res.json()["mfa_required"]:
        mfa_res = client.post(
            "/api/auth/mfa/verify",
            headers={"Authorization": f"Bearer {token}"},
            json={"mfa_code": _totp(USERS_DB["alice_admin"]["mfa_secret"], ts)},
        )
        assert mfa_res.status_code == 200, mfa_res.text
        token = mfa_res.json()["access_token"]
    return token, sid


def test_ws_ticket_policy_registered_protected_and_distinct_from_ws_policy(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    ticket_pol = main.pdp_engine.get_policy_by_id("POL-WS-TICKET-001")
    ws_pol = main.pdp_engine.get_policy_by_id("POL-WS-001")
    assert ticket_pol is not None
    assert ws_pol is not None
    assert ticket_pol["id"] in config.SYSTEM_PROTECTED_POLICY_IDS
    assert ticket_pol["resource"] == "/api/auth/ws-ticket"
    assert ticket_pol["allowed_actions"] == ["POST"]
    assert ticket_pol["required_roles"] == ["ADMIN"]
    assert ticket_pol["require_mfa"] is True
    assert ticket_pol["require_compliant_device"] is True
    assert float(ticket_pol["min_trust"]) == 85.0
    assert ticket_pol["allowed_source_zones"] == ["USER_CORPORATE", "ADMIN_CORE"]

    # POL-WS-001 remains unchanged for /ws/telemetry GET
    assert ws_pol["resource"] == "/ws/telemetry"
    assert ws_pol["allowed_actions"] == ["GET"]
    assert float(ws_pol["min_trust"]) == 85.0

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, _ = _login_admin(client, ts=fake_now)

    # Cannot delete or weaken POL-WS-TICKET-001
    assert client.delete("/api/policies/POL-WS-TICKET-001", headers={"Authorization": f"Bearer {admin_tok}"}).status_code == 403
    for patch in (
        {"min_trust": 40},
        {"require_mfa": False},
        {"required_roles": ["ADMIN", "FINANCE"]},
        {"allowed_source_zones": ["DMZ_PUBLIC", "USER_CORPORATE", "ADMIN_CORE"]},
    ):
        assert (
            client.put(
                "/api/policies/POL-WS-TICKET-001",
                headers={"Authorization": f"Bearer {admin_tok}"},
                json=patch,
            ).status_code
            == 403
        )


def test_ws_ticket_endpoint_authorization_context_binding_and_no_store(client, monkeypatch, caplog):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
    caplog.set_level(logging.DEBUG)

    # 1. Unauthenticated caller denied
    unauth = client.post("/api/auth/ws-ticket")
    assert unauth.status_code == 401

    IdentityProvider.enroll_mfa("alice_admin")
    IdentityProvider.enroll_mfa("bob_finance")

    # 2. STEP_UP_REQUIRED admin denied (missing MFA)
    stepup_tok, _ = _login_admin(client, ts=fake_now, ip="10.0.2.10", verify_mfa=False)
    assert client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {stepup_tok}"}).status_code == 403

    # Also active session without MFA flag denied
    no_mfa_tok = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=False,
        metadata={"source_zone": "USER_CORPORATE", "device_telemetry": {"device_id": "DEV-CORP-MAC-01"}},
    )["access_token"]
    assert client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {no_mfa_tok}"}).status_code == 403

    # 3. Non-admin authenticated user (Bob Finance with MFA & high trust) denied
    bob_login = client.post(
        "/api/auth/login",
        json={"username": "bob_finance", "password": "FinancePass2026!", "source_ip": "10.0.2.25"},
    )
    bob_mfa = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {bob_login.json()['token']['access_token']}"},
        json={"mfa_code": _totp(USERS_DB["bob_finance"]["mfa_secret"], fake_now)},
    )
    assert bob_mfa.status_code == 200
    assert (
        client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {bob_mfa.json()['access_token']}"}).status_code
        == 403
    )

    # 4. Insufficient trust admin denied (< 85)
    fake_now += TOTP_PERIOD_SECONDS
    low_tok, low_sid = _login_admin(client, ts=fake_now, ip="10.0.2.11")
    update_session_trust(low_sid, 84.0)
    assert client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {low_tok}"}).status_code == 403

    # 5. Noncompliant device admin denied
    fake_now += TOTP_PERIOD_SECONDS
    bad_dev_tok, _ = _login_admin(
        client,
        ts=fake_now,
        ip="10.0.2.12",
        device_telemetry={"device_id": "DEV-CORP-MAC-01", "disk_encrypted": False, "antivirus_active": False},
    )
    assert client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {bad_dev_tok}"}).status_code == 403

    # 6. Authorized ADMIN with MFA, compliant posture, trust >= 85 succeeds even if client tries body spoofing
    fake_now += TOTP_PERIOD_SECONDS
    admin_tok, admin_sid = _login_admin(client, ts=fake_now, ip="10.0.2.13")
    res = client.post(
        "/api/auth/ws-ticket",
        headers={"Authorization": f"Bearer {admin_tok}"},
        json={
            "username": "bob_finance",
            "session_id": "sess_spoofed",
            "device_id": "DEV-SPOOF",
            "role": "GUEST",
            "trust_score": 100,
            "jti": "spoof_jti",
        },
    )
    assert res.status_code == 200, res.text
    assert res.headers.get("cache-control") == "no-store"

    body = res.json()
    raw_ticket = body["ticket"]
    assert body["token_type"] == "ws-ticket"
    assert body["expires_in"] == 30
    assert raw_ticket.startswith("wst_")
    # 32 random bytes base64url encoded -> at least 43 chars after prefix
    assert len(raw_ticket[len("wst_") :]) >= 43

    # Only SHA-256 hash stored internally; raw ticket never stored
    expected_hash = hashlib.sha256(raw_ticket.encode("utf-8")).hexdigest()
    assert expected_hash in tokens._WS_TICKETS
    stored_str = repr(tokens._WS_TICKETS)
    assert raw_ticket not in stored_str
    assert tokens._WS_TICKETS[expected_hash]["session_id"] == admin_sid
    assert tokens._WS_TICKETS[expected_hash]["jti"] == ACTIVE_SESSIONS[admin_sid]["active_jti"]
    assert tokens._WS_TICKETS[expected_hash]["username"] == "alice_admin"

    # Raw ticket and hash never appear in audit logs or application logs
    audit_blob = repr(main.AUDIT_LOGS)
    assert raw_ticket not in audit_blob
    assert expected_hash not in audit_blob
    assert raw_ticket not in caplog.text
    assert expected_hash not in caplog.text

    # Consuming returns strictly the authenticated context, never spoofed fields or secrets
    ctx = consume_ws_ticket(raw_ticket)
    assert ctx is not None
    assert ctx["username"] == "alice_admin"
    assert ctx["role"] == "ADMIN"
    assert ctx["session_id"] == admin_sid
    assert ctx["device_id"] == "DEV-CORP-MAC-01"
    assert ctx["mfa_verified"] is True
    assert ctx["posture_compliant"] is True
    for forbidden in ("active_jti", "jti", "access_token", "password_hash", "mfa_secret", "device_telemetry"):
        assert forbidden not in ctx


def test_ws_ticket_single_use_expiry_and_unknown_rejected(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    sess = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        92.0,
        mfa_verified=True,
        metadata={"source_zone": "USER_CORPORATE", "posture": {"is_compliant": True}},
    )
    sid = sess["session_id"]

    # Unknown / blank tickets rejected
    assert consume_ws_ticket("") is None
    assert consume_ws_ticket("wst_nonexistent_ticket_value") is None

    # Single-use: first consumption succeeds, reuse fails
    t1 = create_ws_ticket(sid)["ticket"]
    assert consume_ws_ticket(t1) is not None
    assert consume_ws_ticket(t1) is None

    # Expiry after 30 seconds (deterministic clock advance)
    t2 = create_ws_ticket(sid)["ticket"]
    fake_now += 29.0
    t2_hash = hashlib.sha256(t2.encode("utf-8")).hexdigest()
    assert t2_hash in tokens._WS_TICKETS

    # Advance past 30s TTL -> ticket fails and is purged from store
    fake_now += 1.0
    assert consume_ws_ticket(t2) is None
    assert t2_hash not in tokens._WS_TICKETS


def test_ws_ticket_session_status_rotation_and_binding_checks(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # 1. Revoked session rejects ticket
    s_rev = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 92.0, mfa_verified=True)
    t_rev = create_ws_ticket(s_rev["session_id"])["ticket"]
    assert revoke_session(s_rev["session_id"], reason="USER_LOGOUT") is True
    assert consume_ws_ticket(t_rev) is None

    # 2. Quarantined session rejects ticket
    s_q = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 92.0, mfa_verified=True)
    t_q = create_ws_ticket(s_q["session_id"])["ticket"]
    assert update_session_trust(s_q["session_id"], 20.0, status="QUARANTINED") is True
    assert consume_ws_ticket(t_q) is None

    # 3. Idle-expired session rejects ticket even before 30s ticket TTL elapses
    s_exp = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 92.0, mfa_verified=True)
    # Place session 10s before idle expiry so ticket gets 10s capped expiry or idle expires
    ACTIVE_SESSIONS[s_exp["session_id"]]["idle_timeout_at"] = fake_now + 20.0
    t_exp = create_ws_ticket(s_exp["session_id"])["ticket"]
    fake_now += 21.0
    assert consume_ws_ticket(t_exp) is None

    # 4. Session jti rotation invalidates outstanding tickets
    s_rot = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 92.0, mfa_verified=True)
    t_rot = create_ws_ticket(s_rot["session_id"])["ticket"]
    assert rotate_session_token(s_rot["session_id"]) is not None
    assert consume_ws_ticket(t_rot) is None

    # Even if active_jti is mutated out-of-band without calling rotate_session_token, consumption rejects it
    t_mut = create_ws_ticket(s_rot["session_id"])["ticket"]
    ACTIVE_SESSIONS[s_rot["session_id"]]["active_jti"] = "different_jti_value"
    assert consume_ws_ticket(t_mut) is None

    # 5. Device and session binding mismatches rejected (and consume the ticket so it cannot be retried)
    s_bind = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 92.0, mfa_verified=True)
    t_dev_mismatch = create_ws_ticket(s_bind["session_id"])["ticket"]
    assert consume_ws_ticket(t_dev_mismatch, expected_device_id="DEV-OTHER-99") is None
    assert consume_ws_ticket(t_dev_mismatch, expected_device_id="DEV-CORP-MAC-01") is None

    t_sid_mismatch = create_ws_ticket(s_bind["session_id"])["ticket"]
    assert consume_ws_ticket(t_sid_mismatch, expected_session_id="sess_wrong") is None


def test_ws_ticket_concurrent_consumption_succeeds_exactly_once():
    sess = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 92.0, mfa_verified=True)
    ticket = create_ws_ticket(sess["session_id"])["ticket"]

    num_threads = 16
    barrier = threading.Barrier(num_threads)

    def _worker():
        barrier.wait()
        return consume_ws_ticket(ticket)

    with ThreadPoolExecutor(max_workers=num_threads) as pool:
        results = list(pool.map(lambda _: _worker(), range(num_threads)))

    successes = [r for r in results if r is not None]
    assert len(successes) == 1
    assert successes[0]["session_id"] == sess["session_id"]
    assert successes[0]["username"] == "alice_admin"


def test_ws_ticket_error_responses_never_leak_ticket_or_hash(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, admin_sid = _login_admin(client, ts=fake_now)

    # Spoofing source zone triggers 403 from PEP; error payload never leaks internal tokens/hashes
    err_res = client.post(
        "/api/auth/ws-ticket",
        headers={"Authorization": f"Bearer {admin_tok}", "X-Source-Zone": "ADMIN_CORE"},
    )
    assert err_res.status_code == 403
    assert "wst_" not in err_res.text
    assert ACTIVE_SESSIONS[admin_sid]["active_jti"] not in err_res.text
