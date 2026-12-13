"""
Security and regression tests for Phase 4 Step 4A:
Member 2 Micro-Segmentation & Network API Integration (`GET /api/network/zones`,
`GET /api/network/flows`, and `POST /api/network/simulate-flow` under `POL-NET-001`,
`POL-NET-002`, and `POL-SIM-002`).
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
from app.microsegmentation.gateway import MicroSegmentationGateway, TRAFFIC_FLOW_HISTORY  # noqa: E402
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
    zones_snapshot = copy.deepcopy(config.NETWORK_ZONES)
    TRAFFIC_FLOW_HISTORY.clear()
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
    TRAFFIC_FLOW_HISTORY.clear()
    TRAFFIC_FLOW_HISTORY.extend(flows_snapshot)
    config.NETWORK_ZONES.clear()
    config.NETWORK_ZONES.update(zones_snapshot)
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


def _network_calls(client: TestClient, headers: dict | None = None):
    hdrs = headers or {}
    return [
        ("GET", "/api/network/zones", client.get("/api/network/zones", headers=hdrs)),
        ("GET", "/api/network/flows", client.get("/api/network/flows", headers=hdrs)),
        (
            "POST",
            "/api/network/simulate-flow",
            client.post("/api/network/simulate-flow", headers=hdrs),
        ),
    ]


def test_network_routes_reject_unauthenticated_invalid_revoked_and_expired_sessions(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)

    # 1. Missing auth & malformed/forged bearer tokens rejected (401)
    for _, _, res in _network_calls(client):
        assert res.status_code == 401
    for _, _, res in _network_calls(client, {"Authorization": "Bearer invalid.jwt.token"}):
        assert res.status_code == 401

    IdentityProvider.enroll_mfa("alice_admin")

    # 2. Revoked session rejected (401)
    rev_tok, rev_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    assert revoke_session(rev_sid, reason="USER_LOGOUT") is True
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {rev_tok}"}):
        assert res.status_code == 401

    # 3. Expired session rejected (401)
    fake_now += TOTP_PERIOD_SECONDS
    exp_tok, exp_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.11")
    ACTIVE_SESSIONS[exp_sid]["idle_timeout_at"] = fake_now - 1.0
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {exp_tok}"}):
        assert res.status_code == 401

    assert len(TRAFFIC_FLOW_HISTORY) == 0
    assert len(siem_detector.quarantined_ips) == 0
    assert len(siem_detector.quarantined_devices) == 0


def test_network_routes_enforce_role_mfa_posture_zone_spoofing_and_no_state_mutation(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)

    IdentityProvider.enroll_mfa("alice_admin")
    IdentityProvider.enroll_mfa("bob_finance")

    # 1. Non-ADMIN users (Finance with MFA, Employee) rejected (403)
    bob_tok, _ = _login_user(client, "bob_finance", "FinancePass2026!", ts=fake_now, ip="10.0.2.25")
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {bob_tok}"}):
        assert res.status_code == 403

    dave_tok, _ = _login_user(client, "dave_dev", "DevPass2026!", ts=fake_now, ip="10.0.2.26")
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {dave_tok}"}):
        assert res.status_code == 403

    # 2. Admin without MFA (STEP_UP_REQUIRED and active mfa_verified=False) rejected (403)
    stepup_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10", verify_mfa=False)
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {stepup_tok}"}):
        assert res.status_code == 403

    no_mfa_tok = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=False,
        metadata={"source_zone": "USER_CORPORATE", "device_telemetry": {"device_id": "DEV-CORP-MAC-01"}},
    )["access_token"]
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {no_mfa_tok}"}):
        assert res.status_code == 403

    # 3. Noncompliant device posture rejected (403)
    fake_now += TOTP_PERIOD_SECONDS
    bad_dev_tok, _ = _login_user(
        client,
        "alice_admin",
        "AdminPass2026!",
        ts=fake_now,
        ip="10.0.2.11",
        device_telemetry={"device_id": "DEV-CORP-MAC-01", "disk_encrypted": False, "antivirus_active": False},
    )
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {bad_dev_tok}"}):
        assert res.status_code == 403

    # 4. Disallowed DMZ_PUBLIC source zone rejected (403)
    fake_now += TOTP_PERIOD_SECONDS
    dmz_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.1.50")
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {dmz_tok}"}):
        assert res.status_code == 403

    # 5. Spoofed/conflicting X-Source-Zone header rejected (403 SOURCE_ZONE_MISMATCH)
    fake_now += TOTP_PERIOD_SECONDS
    corp_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.12")
    for _, _, res in _network_calls(client, {"Authorization": f"Bearer {corp_tok}", "X-Source-Zone": "ADMIN_CORE"}):
        assert res.status_code == 403
        assert main.AUDIT_LOGS[0]["policy_id"] == "SOURCE_ZONE_MISMATCH"

    # Denied calls never mutate quarantine lists or simulate the 10.0.2.77 -> 10.0.4.10 flow
    assert len(siem_detector.quarantined_ips) == 0
    assert len(siem_detector.quarantined_devices) == 0
    assert not any(f["dest_ip"] == "10.0.4.10" for f in TRAFFIC_FLOW_HISTORY)


def test_network_trust_thresholds_explicit_deny_and_authorized_schemas(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, admin_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    hdrs = {"Authorization": f"Bearer {admin_tok}"}

    # Trust < 80 denied across all network endpoints
    update_session_trust(admin_sid, 79.0)
    assert client.get("/api/network/zones", headers=hdrs).status_code == 403
    assert client.get("/api/network/flows", headers=hdrs).status_code == 403
    assert client.post("/api/network/simulate-flow", headers=hdrs).status_code == 403

    # Trust 82 allows GET /zones & GET /flows (POL-NET-001/002 min_trust=80) while denying /simulate-flow (POL-SIM-002 min_trust=90)
    update_session_trust(admin_sid, 82.0)
    zones_res = client.get("/api/network/zones", headers=hdrs)
    assert zones_res.status_code == 200
    zones_body = zones_res.json()
    assert {"zones", "total_flows_inspected", "blocked_lateral_attempts"}.issubset(zones_body.keys())
    assert len(zones_body["zones"]) == len(config.NETWORK_ZONES)
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-NET-001"

    flows_res = client.get("/api/network/flows?limit=10", headers=hdrs)
    assert flows_res.status_code == 200
    assert isinstance(flows_res.json(), list)
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-NET-002"
    assert client.get("/api/network/flows?limit=0", headers=hdrs).status_code == 422

    assert client.post("/api/network/simulate-flow", headers=hdrs).status_code == 403
    assert not any(f["dest_ip"] == "10.0.4.10" for f in TRAFFIC_FLOW_HISTORY)

    # Explicit PDP DENY rule cannot be bypassed even at trust 99
    update_session_trust(admin_sid, 99.0)
    for pol_id, res_path, act in (
        ("POL-DENY-ZONES", "/api/network/zones", "GET"),
        ("POL-DENY-FLOWS", "/api/network/flows", "GET"),
        ("POL-DENY-SIMFLOW", "/api/network/simulate-flow", "POST"),
    ):
        main.pdp_engine.add_policy(
            {
                "id": pol_id,
                "resource": res_path,
                "zone": "ADMIN_CORE",
                "effect": "DENY",
                "allowed_actions": [act],
                "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
                "min_trust": 0,
                "required_roles": ["*"],
                "require_mfa": False,
                "require_compliant_device": False,
                "sensitivity": "TOP_SECRET",
                "description": f"Emergency block for {res_path}",
            }
        )
    assert client.get("/api/network/zones", headers=hdrs).status_code == 403
    assert client.get("/api/network/flows", headers=hdrs).status_code == 403
    assert client.post("/api/network/simulate-flow", headers=hdrs).status_code == 403


def test_network_simulate_flow_flag_validation_and_gateway_preservation(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, admin_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    update_session_trust(admin_sid, 95.0)
    hdrs = {"Authorization": f"Bearer {admin_tok}"}

    # 1. Disabled by default -> fail closed (403) without mutating flow history or audit logs
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", False)
    flows_before = len(TRAFFIC_FLOW_HISTORY)
    logs_before = len(main.AUDIT_LOGS)
    assert client.post("/api/network/simulate-flow", headers=hdrs).status_code == 403
    assert len(TRAFFIC_FLOW_HISTORY) == flows_before
    assert len(main.AUDIT_LOGS) == logs_before

    # 2. Production env always fails closed even if ZTNA_ENABLE_SIMULATOR=true
    monkeypatch.setenv("ZTNA_ENV", "production")
    monkeypatch.setenv("ZTNA_ENABLE_SIMULATOR", "true")
    assert client.post("/api/network/simulate-flow", headers=hdrs).status_code == 403
    assert len(TRAFFIC_FLOW_HISTORY) == flows_before
    monkeypatch.delenv("ZTNA_ENV", raising=False)
    monkeypatch.delenv("ZTNA_ENABLE_SIMULATOR", raising=False)

    # 3. Enabled -> validates zones/trust strictly, uses POL-SIM-002, and preserves Member 2 gateway behavior
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)
    bad_zone = client.post(
        "/api/network/simulate-flow?source_zone=FAKE_ZONE&dest_zone=FINANCE_ZONE",
        headers=hdrs,
    )
    assert bad_zone.status_code == 400
    assert not any(f["source_zone"] == "FAKE_ZONE" for f in TRAFFIC_FLOW_HISTORY)

    assert (
        client.post(
            "/api/network/simulate-flow?source_zone=USER_CORPORATE&dest_zone=UNKNOWN_DEST",
            headers=hdrs,
        ).status_code
        == 400
    )
    assert (
        client.post(
            "/api/network/simulate-flow?trust_score=150",
            headers=hdrs,
        ).status_code
        == 422
    )

    # Unbrokered USER_CORPORATE -> FINANCE_ZONE blocked by MicroSegmentationGateway
    blocked_res = client.post(
        "/api/network/simulate-flow?source_zone=USER_CORPORATE&dest_zone=FINANCE_ZONE&has_token=false&trust_score=0.0",
        headers=hdrs,
    )
    assert blocked_res.status_code == 200
    blocked_flow = blocked_res.json()
    assert blocked_flow["action"] == "BLOCKED_LATERAL_BREACH"
    assert blocked_flow["allowed"] is False
    assert main.AUDIT_LOGS[0]["policy_id"] == "POL-SIM-002"

    # Intra-zone and egress-to-DMZ permitted by MicroSegmentationGateway directly and via API
    intra_res = client.post(
        "/api/network/simulate-flow?source_zone=USER_CORPORATE&dest_zone=USER_CORPORATE&has_token=true&trust_score=88.0",
        headers=hdrs,
    )
    assert intra_res.status_code == 200
    assert intra_res.json()["action"] == "FORWARDED"
    assert intra_res.json()["allowed"] is True

    direct_dmz = MicroSegmentationGateway.inspect_flow(
        source_zone="USER_CORPORATE",
        dest_zone="DMZ_PUBLIC",
        source_ip="10.0.2.50",
        dest_ip="10.0.1.20",
        port=443,
        has_ztna_token=False,
        trust_score=0.0,
    )
    assert direct_dmz["action"] == "FORWARDED"
    assert direct_dmz["allowed"] is True
