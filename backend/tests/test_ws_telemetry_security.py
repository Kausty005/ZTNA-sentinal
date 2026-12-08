"""
WebSocket telemetry security and lifecycle tests for Phase 4 Step 3C:
Subprotocol ticket authentication, POL-WS-001 PDP enforcement, ConnectionManager
session tracking/revocation disconnect, and sanitized INITIAL_SNAPSHOT/broadcasts.
"""
import asyncio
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
from starlette.websockets import WebSocketDisconnect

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
    create_ws_ticket,
    revoke_session,
    rotate_session_token,
    update_session_trust,
)
from app.microsegmentation.gateway import TRAFFIC_FLOW_HISTORY  # noqa: E402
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
    flows_snapshot = list(TRAFFIC_FLOW_HISTORY)
    ACTIVE_SESSIONS.clear()
    tokens._WS_TICKETS.clear()
    main.AUDIT_LOGS.clear()
    main.ws_manager.active_connections.clear()
    main.ws_manager.connection_sessions.clear()
    siem_detector.alerts.clear()
    siem_detector.login_attempts.clear()
    siem_detector.user_locations.clear()
    siem_detector.quarantined_ips.clear()
    siem_detector.quarantined_devices.clear()
    yield
    USERS_DB.clear()
    USERS_DB.update(users_snapshot)
    main.pdp_engine.policies = policies_snapshot
    TRAFFIC_FLOW_HISTORY.clear()
    TRAFFIC_FLOW_HISTORY.extend(flows_snapshot)
    ACTIVE_SESSIONS.clear()
    tokens._WS_TICKETS.clear()
    main.AUDIT_LOGS.clear()
    main.ws_manager.active_connections.clear()
    main.ws_manager.connection_sessions.clear()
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
    ip: str = "10.0.2.10",
    verify_mfa: bool = True,
    device_telemetry: dict | None = None,
):
    payload = {
        "username": username,
        "password": password,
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
            json={"mfa_code": _totp(USERS_DB[username]["mfa_secret"], ts)},
        )
        assert mfa_res.status_code == 200, mfa_res.text
        token = mfa_res.json()["access_token"]
    return token, sid


def _assert_ws_rejected(client: TestClient, path: str = "/ws/telemetry", **connect_kwargs):
    with pytest.raises(WebSocketDisconnect) as exc_info:
        with client.websocket_connect(path, **connect_kwargs):
            pass
    assert exc_info.value.code == 1008


def test_ws_rejects_missing_malformed_query_unknown_expired_and_reused_tickets(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now)

    # 1. Missing ticket / subprotocols rejected before accept
    _assert_ws_rejected(client)

    # 2. Invalid / unknown ticket rejected
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", "wst_unknown_ticket_value"])

    # 3. Malformed / ambiguous subprotocol offers rejected without consuming a real ticket
    issued = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {admin_tok}"}).json()
    real_ticket = issued["ticket"]

    malformed_offers = [
        ["ztna-ticket"],
        ["wrong-proto", real_ticket],
        [real_ticket, "ztna-ticket"],
        ["ztna-ticket", "ztna-ticket"],
        ["ztna-ticket", real_ticket, "extra"],
        ["ztna-ticket", admin_tok],  # raw JWT in subprotocol rejected
    ]
    for offer in malformed_offers:
        _assert_ws_rejected(client, subprotocols=offer)

    # Query-string credentials/tickets rejected even when valid subprotocol is also offered
    _assert_ws_rejected(
        client,
        path=f"/ws/telemetry?token={admin_tok}",
        subprotocols=["ztna-ticket", real_ticket],
    )
    _assert_ws_rejected(
        client,
        path=f"/ws/telemetry?ticket={real_ticket}",
        subprotocols=["ztna-ticket", real_ticket],
    )

    # 4. Real ticket still valid after malformed offers, works once, then reuse is rejected
    with client.websocket_connect("/ws/telemetry", subprotocols=["ztna-ticket", real_ticket]) as ws:
        assert ws.accepted_subprotocol == "ztna-ticket"
        assert ws.accepted_subprotocol != real_ticket
        snap = ws.receive_json()
        assert snap["type"] == "INITIAL_SNAPSHOT"

    _assert_ws_rejected(client, subprotocols=["ztna-ticket", real_ticket])

    # 5. Expired ticket rejected (deterministic clock advance >= 30s)
    expired_ticket = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {admin_tok}"}).json()["ticket"]
    fake_now += 31.0
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", expired_ticket])


def test_ws_rejects_revoked_expired_quarantined_and_rotated_sessions(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")

    # 1. Revoked session
    tok_rev, sid_rev = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    t_rev = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {tok_rev}"}).json()["ticket"]
    assert revoke_session(sid_rev, reason="USER_LOGOUT") is True
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_rev])

    # 2. Idle-expired session
    fake_now += TOTP_PERIOD_SECONDS
    tok_exp, sid_exp = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.11")
    t_exp = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {tok_exp}"}).json()["ticket"]
    ACTIVE_SESSIONS[sid_exp]["idle_timeout_at"] = fake_now - 1.0
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_exp])

    # 3. Quarantined session
    fake_now += TOTP_PERIOD_SECONDS
    tok_q, sid_q = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.12")
    t_q = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {tok_q}"}).json()["ticket"]
    assert update_session_trust(sid_q, 20.0, status="QUARANTINED") is True
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_q])

    # 4. Token jti rotation invalidates ticket minted before rotation
    fake_now += TOTP_PERIOD_SECONDS
    tok_rot, sid_rot = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.13")
    t_rot = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {tok_rot}"}).json()["ticket"]
    assert rotate_session_token(sid_rot) is not None
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_rot])

    # Raw ticket value never leaks into audit logs
    assert t_rev not in repr(main.AUDIT_LOGS)
    assert t_rot not in repr(main.AUDIT_LOGS)


def test_ws_pdp_policy_enforcement_denies_role_mfa_posture_trust_zone_and_explicit_deny(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # 1. Non-admin session even with MFA & compliant posture denied by POL-WS-001
    bob_sess = create_access_token(
        "bob_finance",
        "FINANCE",
        "DEV-CORP-WIN-02",
        95.0,
        mfa_verified=True,
        metadata={"source_zone": "USER_CORPORATE", "posture": {"is_compliant": True, "posture_score": 100.0}},
    )
    t_bob = create_ws_ticket(bob_sess["session_id"])["ticket"]
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_bob])

    # 2. Missing MFA denied
    no_mfa_sess = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=False,
        metadata={"source_zone": "USER_CORPORATE", "posture": {"is_compliant": True, "posture_score": 100.0}},
    )
    # Bypass create_ws_ticket guard directly to prove /ws/telemetry also enforces POL-WS-001 if ticket existed
    ACTIVE_SESSIONS[no_mfa_sess["session_id"]]["mfa_verified"] = True
    t_nomfa = create_ws_ticket(no_mfa_sess["session_id"])["ticket"]
    ACTIVE_SESSIONS[no_mfa_sess["session_id"]]["mfa_verified"] = False
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_nomfa])

    # 3. Noncompliant device denied by POL-WS-001
    bad_dev_sess = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=True,
        metadata={"source_zone": "USER_CORPORATE", "posture": {"is_compliant": False, "posture_score": 25.0}},
    )
    t_bad_dev = create_ws_ticket(bad_dev_sess["session_id"])["ticket"]
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_bad_dev])

    # 4. Insufficient trust (< 85) denied by POL-WS-001
    low_trust_sess = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        84.0,
        mfa_verified=True,
        metadata={"source_zone": "USER_CORPORATE", "posture": {"is_compliant": True, "posture_score": 100.0}},
    )
    t_low = create_ws_ticket(low_trust_sess["session_id"])["ticket"]
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_low])

    # 5. Disallowed source zone (DMZ_PUBLIC) & spoofed X-Source-Zone header denied
    dmz_sess = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=True,
        metadata={"source_zone": "DMZ_PUBLIC", "posture": {"is_compliant": True, "posture_score": 100.0}},
    )
    t_dmz = create_ws_ticket(dmz_sess["session_id"])["ticket"]
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_dmz])

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    t_spoof = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {admin_tok}"}).json()["ticket"]
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_spoof], headers={"X-Source-Zone": "ADMIN_CORE"})

    # 6. Explicit PDP DENY rule on /ws/telemetry overrides ALLOW even for full-trust ADMIN
    main.pdp_engine.add_policy(
        {
            "id": "POL-DENY-WS-OVERRIDE",
            "resource": "/ws/telemetry",
            "zone": "ADMIN_CORE",
            "effect": "DENY",
            "allowed_actions": ["GET"],
            "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
            "min_trust": 0,
            "required_roles": ["*"],
            "require_mfa": False,
            "require_compliant_device": False,
            "sensitivity": "TOP_SECRET",
            "description": "Emergency WebSocket freeze",
        }
    )
    t_deny = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {admin_tok}"}).json()["ticket"]
    _assert_ws_rejected(client, subprotocols=["ztna-ticket", t_deny])
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-DENY-WS-OVERRIDE"


def test_ws_authorized_snapshot_sanitization_disconnect_cleanup_and_revocation(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # Seed failed login (contains internal_reason) and revoked session (should not leak into snapshot)
    client.post("/api/auth/login", json={"username": "no_such_user", "password": "bad", "source_ip": "10.0.2.44"})
    revoked_sess = create_access_token("carol_hr", "HR", "DEV-CORP-WIN-03", 80.0)
    revoke_session(revoked_sess["session_id"], reason="USER_LOGOUT")

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, admin_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    ACTIVE_SESSIONS[admin_sid]["password_hash"] = "$argon2id$leaked"
    ACTIVE_SESSIONS[admin_sid]["mfa_secret"] = "LEAK_MFA_SECRET"
    ACTIVE_SESSIONS[admin_sid]["pending_mfa_secret"] = "LEAK_PENDING_SECRET"

    ticket = client.post("/api/auth/ws-ticket", headers={"Authorization": f"Bearer {admin_tok}"}).json()["ticket"]

    with client.websocket_connect("/ws/telemetry", subprotocols=["ztna-ticket", ticket]) as ws:
        assert ws.accepted_subprotocol == "ztna-ticket"
        assert len(main.ws_manager.active_connections) == 1
        assert main.ws_manager.connection_sessions.get(main.ws_manager.active_connections[0]) == admin_sid

        snapshot = ws.receive_json()
        assert snapshot["type"] == "INITIAL_SNAPSHOT"
        payload = snapshot["payload"]

        # Active sessions list contains only sanitized active sessions (revoked excluded)
        sessions = payload["active_sessions"]
        assert len(sessions) == 1
        assert sessions[0]["session_id"] == admin_sid
        assert sessions[0]["username"] == "alice_admin"
        assert sessions[0]["posture_status"] == "COMPLIANT"

        # Recent logs redact failed-login enumeration reason & mask session_id
        login_logs = [l for l in payload["recent_logs"] if l["resource"] == "/api/auth/login" and l["decision"] == "DENY"]
        assert login_logs and login_logs[0]["reason"] == "Authentication failed"

        # No secret/internal leakage in snapshot
        snap_blob = repr(snapshot)
        for forbidden in (
            ACTIVE_SESSIONS[admin_sid]["active_jti"],
            admin_tok,
            ticket,
            "LEAK_MFA_SECRET",
            "LEAK_PENDING_SECRET",
            "$argon2id$",
            "used_totp_steps",
            "device_telemetry",
            "unknown username",
        ):
            assert forbidden not in snap_blob

        # Keepalive works while valid
        ws.send_text("ping")
        assert ws.receive_text() == "pong"

        # Revoking the bound session prevents further telemetry delivery and closes socket on next activity
        assert revoke_session(admin_sid, reason="ADMIN_REVOCATION") is True
        ws.send_text("ping")
        with pytest.raises(WebSocketDisconnect) as exc_info:
            ws.receive_text()
        assert exc_info.value.code == 1008

    # Connection cleanup completed without stale connections
    assert len(main.ws_manager.active_connections) == 0
    assert len(main.ws_manager.connection_sessions) == 0


def test_ws_broadcast_blocks_delivery_to_expired_or_revoked_sockets():
    sent_to_valid = []
    sent_to_revoked = []
    closed_revoked = []

    class _MockSocket:
        def __init__(self, sent_log, closed_log):
            self.sent_log = sent_log
            self.closed_log = closed_log

        async def send_json(self, msg):
            self.sent_log.append(msg)

        async def close(self, code=1000):
            self.closed_log.append(code)

    s_valid = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=True,
        metadata={"source_zone": "USER_CORPORATE", "posture": {"is_compliant": True, "status": "COMPLIANT"}},
    )
    s_rev = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=True,
        metadata={"source_zone": "USER_CORPORATE", "posture": {"is_compliant": True, "status": "COMPLIANT"}},
    )

    sock_valid = _MockSocket(sent_to_valid, [])
    sock_rev = _MockSocket(sent_to_revoked, closed_revoked)

    main.ws_manager.active_connections.extend([sock_valid, sock_rev])
    main.ws_manager.connection_sessions[sock_valid] = s_valid["session_id"]
    main.ws_manager.connection_sessions[sock_rev] = s_rev["session_id"]

    # Revoke second session before broadcast
    assert revoke_session(s_rev["session_id"], reason="USER_LOGOUT") is True

    asyncio.run(
        main.ws_manager.broadcast(
            {"type": "SESSIONS_UPDATED", "payload": [ACTIVE_SESSIONS[s_valid["session_id"]]]}
        )
    )

    assert len(sent_to_valid) == 1
    assert "active_jti" not in repr(sent_to_valid[0])
    assert sent_to_revoked == []
    assert closed_revoked == [1008]
    assert sock_rev not in main.ws_manager.active_connections
    assert sock_rev not in main.ws_manager.connection_sessions
