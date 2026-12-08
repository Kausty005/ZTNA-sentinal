"""
Security and regression tests for Phase 4 Step 3B:
Member 3 HTTP Endpoints (SIEM, Audit Logs, Reports/CSV, Telemetry Stats,
Simulator Execution, and Broadcast/Payload Sanitization).
"""
import asyncio
import base64
import copy
import csv
import hashlib
import hmac
import io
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


def _protected_member3_calls(client: TestClient, headers: dict | None = None):
    hdrs = headers or {}
    return [
        ("GET", "/api/siem/alerts", client.get("/api/siem/alerts", headers=hdrs)),
        ("GET", "/api/siem/quarantined", client.get("/api/siem/quarantined", headers=hdrs)),
        (
            "POST",
            "/api/siem/clear-quarantine?entity=10.0.2.99",
            client.post("/api/siem/clear-quarantine?entity=10.0.2.99", headers=hdrs),
        ),
        ("GET", "/api/audit/logs", client.get("/api/audit/logs", headers=hdrs)),
        ("GET", "/api/reports/nist", client.get("/api/reports/nist", headers=hdrs)),
        ("GET", "/api/reports/logs/csv", client.get("/api/reports/logs/csv", headers=hdrs)),
        ("GET", "/api/telemetry/stats", client.get("/api/telemetry/stats", headers=hdrs)),
        ("POST", "/api/simulator/run/legitimate", client.post("/api/simulator/run/legitimate", headers=hdrs)),
    ]


def test_unauthenticated_non_admin_mfa_posture_and_zone_denials(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)

    # 1. Unauthenticated requests rejected across all 8 Member 3 endpoints
    for method, path, res in _protected_member3_calls(client):
        assert res.status_code == 401, (method, path, res.status_code, res.text)

    IdentityProvider.enroll_mfa("alice_admin")
    IdentityProvider.enroll_mfa("bob_finance")

    # 2. Non-admin user (Bob Finance with MFA) rejected across all 8 endpoints
    bob_tok, _ = _login_user(client, "bob_finance", "FinancePass2026!", ts=fake_now, ip="10.0.2.25")
    for method, path, res in _protected_member3_calls(client, {"Authorization": f"Bearer {bob_tok}"}):
        assert res.status_code == 403, (method, path, res.status_code, res.text)

    # 3. Admin in STEP_UP_REQUIRED (no MFA) rejected across all 8 endpoints
    stepup_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10", verify_mfa=False)
    for method, path, res in _protected_member3_calls(client, {"Authorization": f"Bearer {stepup_tok}"}):
        assert res.status_code == 403, (method, path, res.status_code, res.text)

    # 4. Admin ACTIVE token without mfa_verified rejected across all 8 endpoints
    no_mfa_tok = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        95.0,
        mfa_verified=False,
        metadata={"source_zone": "USER_CORPORATE", "device_telemetry": {"device_id": "DEV-CORP-MAC-01"}},
    )["access_token"]
    for method, path, res in _protected_member3_calls(client, {"Authorization": f"Bearer {no_mfa_tok}"}):
        assert res.status_code == 403, (method, path, res.status_code, res.text)

    # 5. Noncompliant device rejected across all 8 endpoints
    fake_now += TOTP_PERIOD_SECONDS
    bad_dev_tok, _ = _login_user(
        client,
        "alice_admin",
        "AdminPass2026!",
        ts=fake_now,
        ip="10.0.2.11",
        device_telemetry={"device_id": "DEV-CORP-MAC-01", "disk_encrypted": False, "antivirus_active": False},
    )
    for method, path, res in _protected_member3_calls(client, {"Authorization": f"Bearer {bad_dev_tok}"}):
        assert res.status_code == 403, (method, path, res.status_code, res.text)

    # 6. Disallowed DMZ_PUBLIC source zone rejected across all 8 endpoints
    fake_now += TOTP_PERIOD_SECONDS
    dmz_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.1.50")
    for method, path, res in _protected_member3_calls(client, {"Authorization": f"Bearer {dmz_tok}"}):
        assert res.status_code == 403, (method, path, res.status_code, res.text)

    # 7. Source-zone spoofing header X-Source-Zone rejected
    fake_now += TOTP_PERIOD_SECONDS
    corp_tok, _ = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.12")
    for method, path, res in _protected_member3_calls(
        client, {"Authorization": f"Bearer {corp_tok}", "X-Source-Zone": "ADMIN_CORE"}
    ):
        assert res.status_code == 403, (method, path, res.status_code, res.text)


def test_trust_thresholds_and_wrong_http_actions_enforced(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, admin_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    hdrs = {"Authorization": f"Bearer {admin_tok}"}

    # Below 80 -> all monitoring, reports, and state-changing routes denied
    update_session_trust(admin_sid, 79.0)
    assert client.get("/api/siem/alerts", headers=hdrs).status_code == 403
    assert client.get("/api/siem/quarantined", headers=hdrs).status_code == 403
    assert client.get("/api/telemetry/stats", headers=hdrs).status_code == 403
    assert client.get("/api/audit/logs", headers=hdrs).status_code == 403
    assert client.get("/api/reports/nist", headers=hdrs).status_code == 403
    assert client.get("/api/reports/logs/csv", headers=hdrs).status_code == 403
    assert client.post("/api/siem/clear-quarantine?entity=10.0.2.99", headers=hdrs).status_code == 403
    assert client.post("/api/simulator/run/legitimate", headers=hdrs).status_code == 403

    # At 82 -> min_trust 80 monitoring routes allowed; min_trust 85 & 90 routes denied
    update_session_trust(admin_sid, 82.0)
    assert client.get("/api/siem/alerts", headers=hdrs).status_code == 200
    assert client.get("/api/siem/quarantined", headers=hdrs).status_code == 200
    assert client.get("/api/telemetry/stats", headers=hdrs).status_code == 200
    assert client.get("/api/audit/logs", headers=hdrs).status_code == 403
    assert client.get("/api/reports/nist", headers=hdrs).status_code == 403
    assert client.get("/api/reports/logs/csv", headers=hdrs).status_code == 403
    assert client.post("/api/siem/clear-quarantine?entity=10.0.2.99", headers=hdrs).status_code == 403
    assert client.post("/api/simulator/run/legitimate", headers=hdrs).status_code == 403

    # At 86 -> min_trust 85 audit/NIST allowed; min_trust 90 state-changing/CSV denied
    update_session_trust(admin_sid, 86.0)
    assert client.get("/api/audit/logs", headers=hdrs).status_code == 200
    assert client.get("/api/reports/nist", headers=hdrs).status_code == 200
    assert client.get("/api/reports/logs/csv", headers=hdrs).status_code == 403
    assert client.post("/api/siem/clear-quarantine?entity=10.0.2.99", headers=hdrs).status_code == 403
    assert client.post("/api/simulator/run/legitimate", headers=hdrs).status_code == 403

    # Wrong HTTP actions cannot bypass FastAPI or PDP policy enforcement
    assert client.post("/api/audit/logs", headers=hdrs).status_code == 405
    assert client.get("/api/siem/clear-quarantine?entity=10.0.2.99", headers=hdrs).status_code == 405
    assert client.get("/api/simulator/run/legitimate", headers=hdrs).status_code == 405
    assert main.pdp_engine.evaluate("alice_admin", "ADMIN", True, 99.0, True, "/api/audit/logs", "POST", "ADMIN_CORE")["decision"] == "DENY"
    assert main.pdp_engine.evaluate("alice_admin", "ADMIN", True, 99.0, True, "/api/siem/clear-quarantine", "GET", "ADMIN_CORE")["decision"] == "DENY"
    assert main.pdp_engine.evaluate("alice_admin", "ADMIN", True, 99.0, True, "/api/simulator/run/legitimate", "GET", "ADMIN_CORE")["decision"] == "DENY"


def test_quarantine_clearance_denied_no_mutation_and_authorized_audit(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    siem_detector.quarantined_ips.add("198.51.100.77")
    siem_detector.quarantined_devices.add("DEV-CORP-WIN-02")

    IdentityProvider.enroll_mfa("alice_admin")
    IdentityProvider.enroll_mfa("bob_finance")

    # Denied non-admin & low-trust admin cannot mutate quarantine sets
    bob_tok, _ = _login_user(client, "bob_finance", "FinancePass2026!", ts=fake_now, ip="10.0.2.25")
    assert client.post("/api/siem/clear-quarantine?entity=198.51.100.77", headers={"Authorization": f"Bearer {bob_tok}"}).status_code == 403
    assert "198.51.100.77" in siem_detector.quarantined_ips

    fake_now += TOTP_PERIOD_SECONDS
    admin_tok, admin_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    update_session_trust(admin_sid, 86.0)
    assert client.post("/api/siem/clear-quarantine?entity=198.51.100.77", headers={"Authorization": f"Bearer {admin_tok}"}).status_code == 403
    assert "198.51.100.77" in siem_detector.quarantined_ips

    # Full-trust admin rejects malformed entity and clears valid IP + device with audit
    update_session_trust(admin_sid, 95.0)
    hdrs = {"Authorization": f"Bearer {admin_tok}"}
    assert client.post("/api/siem/clear-quarantine?entity=bad;entity!", headers=hdrs).status_code == 400
    assert "198.51.100.77" in siem_detector.quarantined_ips

    res = client.post("/api/siem/clear-quarantine?entity=198.51.100.77", headers=hdrs)
    assert res.status_code == 200
    assert res.json()["cleared"] is True
    assert "198.51.100.77" not in siem_detector.quarantined_ips
    assert main.AUDIT_LOGS[0]["decision"] == "ALLOW"
    assert main.AUDIT_LOGS[0]["username"] == "alice_admin"
    assert "198.51.100.77" in main.AUDIT_LOGS[0]["reason"]


def test_simulator_flag_fail_closed_unknown_scenario_and_authorized_regression(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, admin_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    update_session_trust(admin_sid, 95.0)
    hdrs = {"Authorization": f"Bearer {admin_tok}"}

    # 1. Simulator disabled by default -> fails closed (403) with zero side effects
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", False)
    before_logs = len(main.AUDIT_LOGS)
    res_disabled = client.post("/api/simulator/run/brute_force", headers=hdrs)
    assert res_disabled.status_code == 403
    assert len(main.AUDIT_LOGS) == before_logs
    assert len(siem_detector.quarantined_ips) == 0

    # 2. Even with ZTNA_ENABLE_SIMULATOR=true in production env -> fails closed (403)
    monkeypatch.setenv("ZTNA_ENV", "production")
    monkeypatch.setenv("ZTNA_ENABLE_SIMULATOR", "true")
    assert client.post("/api/simulator/run/brute_force", headers=hdrs).status_code == 403
    assert len(siem_detector.quarantined_ips) == 0
    monkeypatch.delenv("ZTNA_ENV", raising=False)
    monkeypatch.delenv("ZTNA_ENABLE_SIMULATOR", raising=False)

    # 3. Simulator enabled in development -> unknown scenario rejected (404) without scenario side effects
    monkeypatch.setattr(config, "ZTNA_ENABLE_SIMULATOR", True)
    before_alerts = len(siem_detector.alerts)
    unknown_res = client.post("/api/simulator/run/nonexistent_attack", headers=hdrs)
    assert unknown_res.status_code == 404
    assert len(siem_detector.alerts) == before_alerts

    # 4. Authorized execution of all 6 simulator scenarios and NIST report regression
    expected_checks = [
        ("legitimate", lambda d: d.get("pdp_decision") == "ALLOW"),
        ("trust_decay", lambda d: d.get("decay_points_lost", 0) > 0),
        ("lateral_attack", lambda d: d.get("microsegmentation_action") == "BLOCKED_LATERAL_BREACH"),
        ("posture_degrade", lambda d: d.get("pdp_decision") in ("QUARANTINE", "DENY")),
        ("brute_force", lambda d: d.get("ip_quarantined") is True),
        ("impossible_travel", lambda d: "STEP_UP" in d.get("decision", "")),
    ]
    for scenario_id, validator in expected_checks:
        # Keep alice_admin session ACTIVE + high trust across scenarios targeting sessions
        ACTIVE_SESSIONS[admin_sid]["status"] = "ACTIVE"
        ACTIVE_SESSIONS[admin_sid]["mfa_verified"] = True
        ACTIVE_SESSIONS[admin_sid]["current_trust_score"] = 95.0
        ACTIVE_SESSIONS[admin_sid]["metadata"]["anomalies"] = []
        siem_detector.quarantined_devices.discard("DEV-CORP-MAC-01")

        sim_res = client.post(f"/api/simulator/run/{scenario_id}", headers=hdrs)
        assert sim_res.status_code == 200, (scenario_id, sim_res.text)
        assert validator(sim_res.json()), (scenario_id, sim_res.json())
        assert main.AUDIT_LOGS[0]["username"] == "alice_admin"
        assert scenario_id in main.AUDIT_LOGS[0]["reason"]

    # Impossible travel intentionally steps down the active session; restore admin session before NIST report check
    ACTIVE_SESSIONS[admin_sid]["status"] = "ACTIVE"
    ACTIVE_SESSIONS[admin_sid]["mfa_verified"] = True
    ACTIVE_SESSIONS[admin_sid]["current_trust_score"] = 95.0
    nist_res = client.get("/api/reports/nist", headers=hdrs)
    assert nist_res.status_code == 200
    assert nist_res.json()["overall_compliance_percentage"] >= 90


def test_audit_redaction_no_polling_recursion_csv_formula_neutralization_and_stats(client, monkeypatch):
    fake_now = time.time() - 300.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    # Trigger failed login (records internal_reason with enumeration marker in main.AUDIT_LOGS)
    bad_login = client.post(
        "/api/auth/login",
        json={"username": "no_such_user", "password": "wrong", "source_ip": "10.0.2.44"},
    )
    assert bad_login.status_code == 401

    IdentityProvider.enroll_mfa("alice_admin")
    admin_tok, admin_sid = _login_user(client, "alice_admin", "AdminPass2026!", ts=fake_now, ip="10.0.2.10")
    update_session_trust(admin_sid, 95.0)
    hdrs = {"Authorization": f"Bearer {admin_tok}"}

    # Inject formula payloads + secret patterns into an audit log entry and an extra secret key
    main.log_audit_event(
        username="=cmd|'/C calc'!A0",
        role="FINANCE",
        resource="/api/protected/finance/accounts",
        decision="DENY",
        trust_score=50.0,
        device_id="+SUM(1,2)",
        reason='@IMPORTXML("evil") Bearer eyJhbGciOiJIUzI1NiJ9.payload.sig wst_secret12345',
        source_ip="10.0.2.77",
        session_id=admin_sid,
    )
    main.AUDIT_LOGS[0]["mfa_secret"] = "TOP_SECRET_SHOULD_DROP"
    main.AUDIT_LOGS[0]["password_hash"] = "$argon2id$should_drop"

    # Also test leading minus and leading whitespace before '='
    main.log_audit_event(
        username=" -2+3",
        role="EMPLOYEE",
        resource="/api/protected/hr/directory",
        decision="DENY",
        trust_score=40.0,
        device_id="\t=1+1",
        reason="  =HYPERLINK(\"http://evil.test\",\"click\")",
        source_ip="10.0.2.78",
        session_id=admin_sid,
    )

    # 1. GET /api/audit/logs redacts failed-login internal reasons, masks session_id, drops secrets, and does not append ALLOW polling entries
    log_count_before = len(main.AUDIT_LOGS)
    audit_res = client.get("/api/audit/logs?limit=20", headers=hdrs)
    assert audit_res.status_code == 200
    assert len(main.AUDIT_LOGS) == log_count_before  # No polling flood / recursion on ALLOW

    returned_logs = audit_res.json()
    audit_blob = repr(returned_logs)
    assert admin_sid not in audit_blob
    assert "unknown username" not in audit_blob.lower()
    assert "TOP_SECRET_SHOULD_DROP" not in audit_blob
    assert "$argon2id$" not in audit_blob
    assert "eyJhbGciOiJIUzI1NiJ9" not in audit_blob
    assert "wst_secret12345" not in audit_blob
    assert any(item["resource"] == "/api/auth/login" and item["reason"] == "Authentication failed" for item in returned_logs)

    # 2. CSV export protects against formula injection, sets no-store, and preserves valid CSV structure
    csv_res = client.get("/api/reports/logs/csv", headers=hdrs)
    assert csv_res.status_code == 200
    assert csv_res.headers.get("content-type", "").startswith("text/csv")
    assert csv_res.headers.get("cache-control") == "no-store"

    parsed_rows = list(csv.reader(io.StringIO(csv_res.text)))
    assert parsed_rows[0] == ["timestamp", "username", "role", "resource", "decision", "trust_score", "device_id", "reason"]
    formula_cells = [row[1] for row in parsed_rows[1:]] + [row[6] for row in parsed_rows[1:]] + [row[7] for row in parsed_rows[1:]]
    for cell in formula_cells:
        if cell:
            assert not cell.lstrip().startswith(("=", "+", "-", "@")), f"Unneutralized CSV formula cell: {cell!r}"
    assert "'=cmd|'/C calc'!A0" in csv_res.text
    assert "'+SUM(1,2)" in csv_res.text
    assert "' -2+3" in csv_res.text
    assert "'\t=1+1" in csv_res.text
    assert "'@IMPORTXML" in csv_res.text
    assert "unknown username" not in csv_res.text.lower()
    assert "TOP_SECRET_SHOULD_DROP" not in csv_res.text

    # 3. Telemetry stats exclude revoked and idle-expired sessions and expose no raw sessions/secrets
    revoked_sess = create_access_token("carol_hr", "HR", "DEV-CORP-WIN-03", 80.0)
    revoke_session(revoked_sess["session_id"], reason="USER_LOGOUT")
    expired_sess = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    ACTIVE_SESSIONS[expired_sess["session_id"]]["idle_timeout_at"] = fake_now - 5.0

    stats_res = client.get("/api/telemetry/stats", headers=hdrs)
    assert stats_res.status_code == 200
    stats_body = stats_res.json()
    assert stats_body["active_sessions"] == 1
    assert "sessions" not in stats_body
    assert admin_sid not in repr(stats_body)


def test_ws_broadcast_sanitization_for_simulator_sessions_and_audit_alerts(monkeypatch):
    captured = []

    class _FakeWebSocket:
        async def send_json(self, data):
            captured.append(data)

    monkeypatch.setattr(main.ws_manager, "active_connections", [_FakeWebSocket()])

    sess = create_access_token(
        "bob_finance",
        "FINANCE",
        "DEV-CORP-WIN-02",
        88.0,
        mfa_verified=True,
        metadata={
            "source_zone": "USER_CORPORATE",
            "posture": {"status": "COMPLIANT"},
            "device_telemetry": {"device_id": "DEV-CORP-WIN-02", "raw_blob": "RAW_TELEMETRY_SECRET"},
        },
    )
    sid = sess["session_id"]
    jti = ACTIVE_SESSIONS[sid]["active_jti"]

    async def _run():
        # Run simulator directly (which calls self.log_event("SESSIONS_UPDATED", get_sanitized_telemetry_sessions()))
        res = main.simulator.run_legitimate_access(target_username="bob_finance")
        assert res["pdp_decision"] == "ALLOW"

        # Broadcast raw-style AUDIT_EVENT and THREAT_ALERT through ws_manager.broadcast
        await main.ws_manager.broadcast(
            {
                "type": "AUDIT_EVENT",
                "payload": {
                    "id": "evt_1",
                    "username": "no_such_user",
                    "role": "UNKNOWN",
                    "session_id": sid,
                    "resource": "/api/auth/login",
                    "decision": "DENY",
                    "trust_score": 0.0,
                    "device_id": "UNKNOWN",
                    "reason": "Invalid username or password (unknown username)",
                    "mfa_secret": "SECRET_DROP",
                },
            }
        )
        await main.ws_manager.broadcast(
            {
                "type": "THREAT_ALERT",
                "payload": {
                    "id": "ALT-1",
                    "threat_type": "TEST",
                    "severity": "HIGH",
                    "source_ip": "10.0.2.5",
                    "username": "alice_admin",
                    "description": "Token Bearer eyJhbGciOiJIUzI1NiJ9.aaa.bbb leaked",
                    "remediation": "Revoke",
                    "internal_secret": "DROP_ME",
                },
            }
        )
        await asyncio.sleep(0)

    asyncio.run(_run())

    assert captured, "Expected sanitized WebSocket broadcast messages"
    blob = repr(captured)
    assert jti not in blob
    assert "RAW_TELEMETRY_SECRET" not in blob
    assert "SECRET_DROP" not in blob
    assert "DROP_ME" not in blob
    assert "unknown username" not in blob.lower()
    assert "eyJhbGciOiJIUzI1NiJ9" not in blob

    audit_msgs = [m for m in captured if m.get("type") == "AUDIT_EVENT" and m.get("payload", {}).get("resource") == "/api/auth/login"]
    assert audit_msgs
    assert audit_msgs[0]["payload"]["reason"] == "Authentication failed"
    assert audit_msgs[0]["payload"]["session_id"] != sid
