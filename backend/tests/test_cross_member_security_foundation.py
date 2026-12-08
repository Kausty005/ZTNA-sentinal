"""
Unit and integration tests for Phase 4 Step 2:
Shared Security Foundation (mandatory cross-member policies, ZTNA_ENABLE_SIMULATOR,
explicit CORS allowlist, and sanitized telemetry session helper).
"""
import base64
import copy
import hashlib
import hmac
from pathlib import Path
import struct
import sys
import time
import warnings

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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
    get_sanitized_telemetry_sessions,
    revoke_session,
    update_session_trust,
)
from app.policy.pdp import (  # noqa: E402
    PolicyDecisionPoint,
    PolicyValidationError,
    ProtectedPolicyError,
)
from app.siem.detector import siem_detector  # noqa: E402


EXPECTED_NEW_MANDATORY_POLICIES = {
    "POL-NET-001": ("/api/network/zones", ["GET"], 80),
    "POL-NET-002": ("/api/network/flows", ["GET"], 80),
    "POL-SIEM-001": ("/api/siem/alerts", ["GET"], 80),
    "POL-SIEM-002": ("/api/siem/quarantined", ["GET"], 80),
    "POL-SIEM-003": ("/api/siem/clear-quarantine", ["POST"], 90),
    "POL-SIM-001": ("/api/simulator/run/*", ["POST"], 90),
    "POL-SIM-002": ("/api/network/simulate-flow", ["POST"], 90),
    "POL-AUD-001": ("/api/audit/logs", ["GET"], 85),
    "POL-REP-001": ("/api/reports/nist", ["GET"], 85),
    "POL-REP-002": ("/api/reports/logs/csv", ["GET"], 90),
    "POL-TEL-001": ("/api/telemetry/stats", ["GET"], 80),
    "POL-WS-001": ("/ws/telemetry", ["GET"], 85),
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


def test_mandatory_policies_registered_unique_and_schema_valid():
    policies = config.RESOURCE_POLICIES
    ids = [pol["id"] for pol in policies]
    assert len(ids) == len(set(ids)), "Duplicate policy IDs found in RESOURCE_POLICIES"

    resource_effects = [(pol["resource"].rstrip("/") or "/", pol["effect"]) for pol in policies]
    assert len(resource_effects) == len(set(resource_effects)), "Resource/effect collision in RESOURCE_POLICIES"

    pdp = PolicyDecisionPoint()
    for pol in policies:
        validated = pdp._validate_normalized_policy(pol)
        assert validated["protected"] is True
        assert pol["id"] in config.SYSTEM_PROTECTED_POLICY_IDS

    for pol_id, (expected_resource, expected_actions, expected_trust) in EXPECTED_NEW_MANDATORY_POLICIES.items():
        pol = pdp.get_policy_by_id(pol_id)
        assert pol is not None, f"Missing mandatory policy {pol_id}"
        assert pol["resource"] == expected_resource
        assert pol["effect"] == "ALLOW"
        assert pol["allowed_actions"] == expected_actions
        assert float(pol["min_trust"]) == float(expected_trust)
        assert pol["required_roles"] == ["ADMIN"]
        assert pol["require_mfa"] is True
        assert pol["require_compliant_device"] is True
        assert pol["zone"] == "ADMIN_CORE"
        assert pol["allowed_source_zones"] == ["USER_CORPORATE", "ADMIN_CORE"]
        assert "DMZ_PUBLIC" not in pol["allowed_source_zones"]
        assert "*" not in pol["required_roles"]


def test_mandatory_policy_trust_roles_zones_actions_and_deny_precedence():
    pdp = PolicyDecisionPoint()

    # Verify every single one of the 12 mandatory policies across allow and denial dimensions
    all_actions = {"GET", "POST", "PUT", "DELETE"}
    for pol_id, (resource, expected_actions, min_trust) in EXPECTED_NEW_MANDATORY_POLICIES.items():
        target_path = "/api/simulator/run/brute_force" if resource == "/api/simulator/run/*" else resource
        valid_action = expected_actions[0]
        wrong_actions = sorted(all_actions - set(expected_actions))

        for valid_zone in ("USER_CORPORATE", "ADMIN_CORE"):
            allow_res = pdp.evaluate(
                "alice_admin", "ADMIN", True, float(min_trust), True, target_path, valid_action, valid_zone
            )
            assert allow_res["decision"] == "ALLOW", (pol_id, valid_zone, allow_res)
            assert allow_res["policy_id"] == pol_id

        for bad_action in wrong_actions:
            bad_act_res = pdp.evaluate(
                "alice_admin", "ADMIN", True, 99.0, True, target_path, bad_action, "ADMIN_CORE"
            )
            assert bad_act_res["decision"] == "DENY", (pol_id, bad_action, bad_act_res)

        for bad_role in ("FINANCE", "HR", "EMPLOYEE", "GUEST"):
            bad_role_res = pdp.evaluate(
                "user_x", bad_role, True, 99.0, True, target_path, valid_action, "ADMIN_CORE"
            )
            assert bad_role_res["decision"] == "DENY", (pol_id, bad_role, bad_role_res)

        for bad_zone in ("DMZ_PUBLIC", "FINANCE_ZONE", "HR_ZONE", "UNKNOWN_ZONE"):
            bad_zone_res = pdp.evaluate(
                "alice_admin", "ADMIN", True, 99.0, True, target_path, valid_action, bad_zone
            )
            assert bad_zone_res["decision"] == "DENY", (pol_id, bad_zone, bad_zone_res)

        low_trust_res = pdp.evaluate(
            "alice_admin", "ADMIN", True, float(min_trust) - 1.0, True, target_path, valid_action, "ADMIN_CORE"
        )
        assert low_trust_res["decision"] == "DENY", (pol_id, low_trust_res)

        noncompliant_res = pdp.evaluate(
            "alice_admin", "ADMIN", True, 99.0, False, target_path, valid_action, "ADMIN_CORE"
        )
        assert noncompliant_res["decision"] == "DENY", (pol_id, noncompliant_res)

        no_mfa_res = pdp.evaluate(
            "alice_admin", "ADMIN", False, 99.0, True, target_path, valid_action, "ADMIN_CORE"
        )
        assert no_mfa_res["decision"] == "STEP_UP_MFA", (pol_id, no_mfa_res)

    # /api/simulator/run/* matches intended scenario routes and rejects unrelated paths
    for sim_path in ("/api/simulator/run/legitimate", "/api/simulator/run/impossible_travel"):
        assert pdp.get_policy_for_resource(sim_path)["id"] == "POL-SIM-001"
    for unrelated_sim in (
        "/api/simulator",
        "/api/simulator/status",
        "/api/simulator/run_evil",
        "/api/simulator/run2/legitimate",
    ):
        deny_unrelated = pdp.evaluate(
            "alice_admin", "ADMIN", True, 99.0, True, unrelated_sim, "POST", "ADMIN_CORE"
        )
        assert deny_unrelated["decision"] == "DENY"
        assert deny_unrelated["policy_id"] == "DEFAULT_DENY_FALLBACK"

    # /ws/telemetry matches exact policy without broadening WebSocket path authorization
    assert pdp.get_policy_for_resource("/ws/telemetry")["id"] == "POL-WS-001"
    for unrelated_ws in ("/ws", "/ws/other", "/ws/telemetry/extra", "/ws/telemetry_admin"):
        deny_ws = pdp.evaluate(
            "alice_admin", "ADMIN", True, 99.0, True, unrelated_ws, "GET", "ADMIN_CORE"
        )
        assert deny_ws["decision"] == "DENY"
        assert deny_ws["policy_id"] == "DEFAULT_DENY_FALLBACK"

    # Explicit DENY retains precedence even for ADMIN on new mandatory resources
    pdp.add_policy(
        {
            "id": "POL-DENY-AUD-TEST",
            "resource": "/api/audit/logs",
            "zone": "ADMIN_CORE",
            "effect": "DENY",
            "allowed_actions": ["GET"],
            "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
            "min_trust": 0,
            "required_roles": ["*"],
            "require_mfa": False,
            "require_compliant_device": False,
            "sensitivity": "TOP_SECRET",
            "description": "Emergency audit freeze",
        }
    )
    deny_res = pdp.evaluate("alice_admin", "ADMIN", True, 99.0, True, "/api/audit/logs", "GET", "ADMIN_CORE")
    assert deny_res["decision"] == "DENY"
    assert deny_res["policy_id"] == "POL-DENY-AUD-TEST"


def test_new_mandatory_policies_protected_against_weakening_deletion_and_duplication(client, monkeypatch):
    fake_now = time.time() - 60.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    IdentityProvider.enroll_mfa("alice_admin")
    login_res = client.post(
        "/api/auth/login",
        json={"username": "alice_admin", "password": "AdminPass2026!", "source_ip": "10.0.2.10"},
    )
    assert login_res.status_code == 200
    step_token = login_res.json()["token"]["access_token"]
    mfa_res = client.post(
        "/api/auth/mfa/verify",
        headers={"Authorization": f"Bearer {step_token}"},
        json={"mfa_code": _totp(USERS_DB["alice_admin"]["mfa_secret"], fake_now)},
    )
    assert mfa_res.status_code == 200
    admin_tok = mfa_res.json()["access_token"]

    for pol_id, (resource, _, _) in EXPECTED_NEW_MANDATORY_POLICIES.items():
        # Cannot delete mandatory policy
        del_res = client.delete(f"/api/policies/{pol_id}", headers={"Authorization": f"Bearer {admin_tok}"})
        assert del_res.status_code == 403, (pol_id, del_res.text)

        # Cannot weaken mandatory policy on any protection dimension
        for patch in (
            {"min_trust": 10},
            {"require_mfa": False},
            {"require_compliant_device": False},
            {"required_roles": ["ADMIN", "FINANCE"]},
            {"allowed_source_zones": ["DMZ_PUBLIC", "USER_CORPORATE", "ADMIN_CORE"]},
        ):
            put_res = client.put(
                f"/api/policies/{pol_id}",
                headers={"Authorization": f"Bearer {admin_tok}"},
                json=patch,
            )
            assert put_res.status_code == 403, (pol_id, patch, put_res.text)

        # Cannot create colliding ALLOW rule on protected resource
        assert pytest.raises(ProtectedPolicyError, main.pdp_engine.create_policy, {
            "id": "POL-OVERRIDE-TEST",
            "resource": resource,
            "zone": "ADMIN_CORE",
            "effect": "ALLOW",
            "allowed_actions": ["GET", "POST"],
            "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
            "min_trust": 95,
            "required_roles": ["ADMIN"],
            "require_mfa": True,
            "require_compliant_device": True,
            "sensitivity": "TOP_SECRET",
            "description": "Duplicate override attempt",
        })

    # Tightening POL-WS-001 (e.g. raising min_trust) remains permitted through strict PDP validation
    harden_res = client.put(
        "/api/policies/POL-WS-001",
        headers={"Authorization": f"Bearer {admin_tok}"},
        json={"min_trust": 92},
    )
    assert harden_res.status_code == 200
    assert harden_res.json()["policy"]["min_trust"] == 92

    # Non-/api arbitrary paths outside concrete /ws/telemetry are still rejected
    with pytest.raises(PolicyValidationError):
        main.pdp_engine._validate_normalized_policy(
            {
                "id": "POL-BAD-WS",
                "resource": "/ws/*",
                "zone": "ADMIN_CORE",
                "effect": "ALLOW",
                "allowed_actions": ["GET"],
                "allowed_source_zones": ["ADMIN_CORE"],
                "min_trust": 85,
                "required_roles": ["ADMIN"],
                "require_mfa": True,
                "require_compliant_device": True,
            }
        )


def test_simulator_env_flag_defaults_validation_and_production_fail_closed():
    # Defaults to disabled everywhere when unset
    assert config.resolve_simulator_enabled(enabled="", env="production") is False
    assert config.resolve_simulator_enabled(enabled="", env="development") is False
    assert config.resolve_simulator_enabled(enabled="", env="demo") is False
    assert config.resolve_simulator_enabled(enabled="", env="test") is False

    # Explicit enablement permitted only in development/demo/test
    for env_name in ("development", "dev", "demo", "test", "testing"):
        assert config.resolve_simulator_enabled(enabled="true", env=env_name) is True
        assert config.resolve_simulator_enabled(enabled="1", env=env_name) is True
        assert config.resolve_simulator_enabled(enabled="false", env=env_name) is False

    # Production fails closed even if enablement is explicitly requested
    for prod_env in ("production", "prod"):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            assert config.resolve_simulator_enabled(enabled="true", env=prod_env) is False
            assert config.resolve_simulator_enabled(enabled="1", env=prod_env) is False
            assert len(caught) >= 2

    # Unsupported/unknown environments also fail closed
    with warnings.catch_warnings(record=True):
        warnings.simplefilter("always")
        assert config.resolve_simulator_enabled(enabled="true", env="staging") is False

    # Invalid boolean values raise ValueError in every environment
    for bad_val in ("maybe", "2", "enable", "true_ish"):
        with pytest.raises(ValueError):
            config.resolve_simulator_enabled(enabled=bad_val, env="development")
        with pytest.raises(ValueError):
            config.resolve_simulator_enabled(enabled=bad_val, env="production")


def test_cors_origin_parsing_validation_and_middleware_enforcement(client):
    # Dev defaults include local dashboard server origins; production defaults restrictive (empty)
    assert config.resolve_cors_origins(origins="", env="development") == [
        "http://localhost:3050",
        "http://127.0.0.1:3050",
    ]
    assert config.resolve_cors_origins(origins="", env="production") == []

    # Explicit validated allowlist works and deduplicates
    parsed = config.resolve_cors_origins(
        origins=" https://soc.example.com , https://admin.example.com:8443 , https://soc.example.com ",
        env="production",
    )
    assert parsed == ["https://soc.example.com", "https://admin.example.com:8443"]

    # Rejects wildcard origins, wildcard subdomains, paths, queries, credentials, and invalid schemes
    invalid_origins = [
        "*",
        "http://localhost:3050,*",
        "https://*.example.com",
        "ftp://example.com",
        "http://localhost:3050/",
        "http://localhost:3050/api",
        "http://localhost:3050?foo=bar",
        "https://user:pass@example.com",
        "not-a-url",
        "http://localhost:3050, ",
    ]
    for bad in invalid_origins:
        with pytest.raises(ValueError):
            config.resolve_cors_origins(origins=bad, env="development")

    # FastAPI middleware configuration never combines wildcard origins with credentials
    cors_mw = [mw for mw in main.app.user_middleware if mw.cls is CORSMiddleware]
    assert len(cors_mw) == 1
    assert "*" not in cors_mw[0].kwargs["allow_origins"]
    assert cors_mw[0].kwargs["allow_credentials"] is True
    assert set(cors_mw[0].kwargs["allow_methods"]) == {"GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"}
    assert set(cors_mw[0].kwargs["allow_headers"]) == {
        "Authorization",
        "Content-Type",
        "X-Device-Id",
        "X-Source-Zone",
    }

    # Allowed dev origins pass CORS preflight with required dashboard headers and credentials
    for allowed_origin in ("http://localhost:3050", "http://127.0.0.1:3050"):
        preflight_ok = client.options(
            "/api/auth/login",
            headers={
                "Origin": allowed_origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Authorization, Content-Type, X-Device-Id, X-Source-Zone",
            },
        )
        assert preflight_ok.status_code == 200
        ok_headers = {k.lower(): v for k, v in preflight_ok.headers.items()}
        assert ok_headers.get("access-control-allow-origin") == allowed_origin
        assert ok_headers.get("access-control-allow-credentials") == "true"
        allowed_hdrs = {h.strip().lower() for h in ok_headers.get("access-control-allow-headers", "").split(",")}
        assert {"authorization", "content-type", "x-device-id", "x-source-zone"}.issubset(allowed_hdrs)

    # Disallowed origin fails preflight and gets no Access-Control-Allow-Origin
    preflight_bad = client.options(
        "/api/auth/login",
        headers={
            "Origin": "https://evil.example.com",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert preflight_bad.status_code == 400
    assert "access-control-allow-origin" not in {k.lower(): v for k, v in preflight_bad.headers.items()}

    ok_res = client.get("/api/public/announcements", headers={"Origin": "http://localhost:3050"})
    assert ok_res.status_code == 200
    assert ok_res.headers.get("access-control-allow-origin") == "http://localhost:3050"

    denied_res = client.get("/api/public/announcements", headers={"Origin": "https://evil.example.com"})
    assert denied_res.status_code == 200
    assert "access-control-allow-origin" not in {k.lower(): v for k, v in denied_res.headers.items()}

    # Production CORS behavior: empty default rejects cross-origin preflights; explicit HTTPS allows only that origin
    prod_default_app = FastAPI()
    prod_default_app.add_middleware(
        CORSMiddleware,
        allow_origins=config.resolve_cors_origins(origins="", env="production"),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Device-Id", "X-Source-Zone"],
    )

    @prod_default_app.get("/ping")
    def _ping_default():
        return {"ok": True}

    prod_default_client = TestClient(prod_default_app)
    assert (
        prod_default_client.options(
            "/ping",
            headers={"Origin": "http://localhost:3050", "Access-Control-Request-Method": "GET"},
        ).status_code
        == 400
    )

    prod_https_app = FastAPI()
    prod_https_app.add_middleware(
        CORSMiddleware,
        allow_origins=config.resolve_cors_origins(
            origins="https://dashboard.ztna.example.com", env="production"
        ),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Device-Id", "X-Source-Zone"],
    )

    @prod_https_app.get("/ping")
    def _ping_https():
        return {"ok": True}

    prod_https_client = TestClient(prod_https_app)
    prod_ok = prod_https_client.options(
        "/ping",
        headers={
            "Origin": "https://dashboard.ztna.example.com",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Authorization, Content-Type, X-Device-Id, X-Source-Zone",
        },
    )
    assert prod_ok.status_code == 200
    assert prod_ok.headers.get("access-control-allow-origin") == "https://dashboard.ztna.example.com"
    assert prod_ok.headers.get("access-control-allow-credentials") == "true"
    assert (
        prod_https_client.options(
            "/ping",
            headers={"Origin": "http://localhost:3050", "Access-Control-Request-Method": "GET"},
        ).status_code
        == 400
    )


def test_sanitized_telemetry_helper_preserves_soc_fields_and_strips_secrets(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    active = create_access_token(
        "alice_admin",
        "ADMIN",
        "DEV-CORP-MAC-01",
        92.0,
        mfa_verified=True,
        metadata={
            "source_ip": "10.0.2.10",
            "source_zone": "USER_CORPORATE",
            "posture": {"status": "COMPLIANT", "posture_score": 100.0},
            "device_telemetry": {"device_id": "DEV-CORP-MAC-01", "os_version": "macOS 14.4", "raw_dump": "secret"},
            "pending_mfa_secret": "SHOULD_NOT_LEAK",
            "mfa_secret": "SHOULD_NOT_LEAK_2",
            "last_totp_step": 123456,
            "password_hash": "$argon2id$should_not_leak",
        },
    )
    expired = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    revoked = create_access_token("carol_hr", "HR", "DEV-CORP-WIN-03", 80.0)
    revoke_session(revoked["session_id"], reason="USER_LOGOUT")

    # Expire only `expired` via idle timeout within retention window while keeping `active` alive
    ACTIVE_SESSIONS[expired["session_id"]]["idle_timeout_at"] = fake_now - 10.0
    ACTIVE_SESSIONS[expired["session_id"]]["last_activity"] = fake_now - (config.SESSION_IDLE_TIMEOUT_MINUTES * 60 + 10)

    # Also simulate extra sensitive fields inside session storage directly
    ACTIVE_SESSIONS[active["session_id"]]["password_hash"] = "$argon2id$leaked"
    ACTIVE_SESSIONS[active["session_id"]]["mfa_secret"] = "TOPSECRETKEY"
    ACTIVE_SESSIONS[active["session_id"]]["pending_mfa_secret"] = "PENDINGKEY"
    ACTIVE_SESSIONS[active["session_id"]]["last_totp_step"] = 999999

    # Default telemetry view excludes terminal REVOKED and EXPIRED sessions and strips sensitive fields
    telemetry_sessions = get_sanitized_telemetry_sessions()
    assert len(telemetry_sessions) == 1
    entry = telemetry_sessions[0]

    for expected_key in (
        "session_id",
        "username",
        "role",
        "device_id",
        "status",
        "current_trust_score",
        "mfa_verified",
        "created_at",
        "last_activity",
        "expires_at",
        "idle_timeout_at",
        "source_ip",
        "source_zone",
        "posture_status",
    ):
        assert expected_key in entry

    assert entry["session_id"] == active["session_id"]
    assert entry["username"] == "alice_admin"
    assert entry["posture_status"] == "COMPLIANT"

    forbidden_keys = {
        "active_jti",
        "access_token",
        "token",
        "password_hash",
        "mfa_secret",
        "pending_mfa_secret",
        "last_totp_step",
        "device_telemetry",
        "metadata",
    }
    assert forbidden_keys.isdisjoint(entry.keys())

    serialized = repr(entry)
    assert ACTIVE_SESSIONS[active["session_id"]]["active_jti"] not in serialized
    assert active["access_token"] not in serialized
    assert "SHOULD_NOT_LEAK" not in serialized
    assert "TOPSECRETKEY" not in serialized
    assert "PENDINGKEY" not in serialized
    assert "$argon2id$" not in serialized
    assert "raw_dump" not in serialized

    # include_inactive=True returns active + historical revoked/expired records, all sanitized
    all_telemetry = get_sanitized_telemetry_sessions(include_inactive=True)
    assert {s["session_id"] for s in all_telemetry} == {
        active["session_id"],
        expired["session_id"],
        revoked["session_id"],
    }
    for hist in all_telemetry:
        assert forbidden_keys.isdisjoint(hist.keys())
    assert update_session_trust(active["session_id"], 89.0) is True
