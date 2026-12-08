"""
Unit tests for Member 1 Phase 2 Step 1: JWT hardening and session lifecycle management.
"""
from pathlib import Path
import sys
import warnings

import jwt
import pytest

# Ensure `backend/` is importable regardless of pytest working directory
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import config  # noqa: E402
from app.auth import tokens  # noqa: E402
from app.auth.tokens import (  # noqa: E402
    ACTIVE_SESSIONS,
    cleanup_expired_sessions,
    create_access_token,
    decode_access_token,
    get_session,
    list_active_sessions,
    revoke_session,
    touch_session_activity,
    update_session_trust,
)


@pytest.fixture(autouse=True)
def isolated_session_store():
    """Ensure ACTIVE_SESSIONS starts and ends clean for every test."""
    ACTIVE_SESSIONS.clear()
    yield
    ACTIVE_SESSIONS.clear()


def test_token_creation_includes_required_claims():
    resp = create_access_token(
        username="bob_finance",
        role="FINANCE",
        device_id="DEV-CORP-WIN-02",
        initial_trust_score=88.0,
        mfa_verified=True,
        source_ip="10.0.2.45",
    )
    claims = decode_access_token(resp["access_token"])
    assert claims is not None
    for required in ("sub", "role", "device_id", "session_id", "jti", "iss", "aud", "iat", "exp", "mfa_verified"):
        assert required in claims

    assert claims["sub"] == "bob_finance"
    assert claims["role"] == "FINANCE"
    assert claims["device_id"] == "DEV-CORP-WIN-02"
    assert claims["session_id"] == resp["session_id"]
    assert claims["iss"] == config.JWT_ISSUER
    assert claims["aud"] == config.JWT_AUDIENCE
    assert claims["mfa_verified"] is True


def test_session_creation_preserves_required_and_lifecycle_keys():
    resp = create_access_token(
        username="alice_admin",
        role="ADMIN",
        device_id="DEV-CORP-MAC-01",
        initial_trust_score=92.5,
        mfa_verified=False,
        metadata={"country": "US"},
        source_ip="10.0.2.10",
    )
    sess = get_session(resp["session_id"])
    assert sess is not None

    # Existing required keys
    for key in (
        "session_id",
        "username",
        "role",
        "device_id",
        "created_at",
        "last_activity",
        "current_trust_score",
        "mfa_verified",
        "metadata",
        "status",
    ):
        assert key in sess

    # New lifecycle keys
    for key in (
        "active_jti",
        "expires_at",
        "idle_timeout_at",
        "last_mfa_at",
        "mfa_elevation_applied",
        "used_totp_steps",
        "revoked_at",
        "source_ip",
    ):
        assert key in sess

    assert sess["status"] == "ACTIVE"
    assert sess["last_mfa_at"] is None
    assert sess["mfa_elevation_applied"] is False
    assert sess["used_totp_steps"] == []
    assert sess["revoked_at"] is None
    assert sess["source_ip"] == "10.0.2.10"


def test_unique_jti_and_full_strength_session_ids():
    jtis = set()
    session_ids = set()
    for _ in range(10):
        resp = create_access_token("dave_dev", "EMPLOYEE", "DEV-CORP-LINUX-04", 75.0)
        claims = decode_access_token(resp["access_token"])
        assert claims is not None
        jtis.add(claims["jti"])
        session_ids.add(resp["session_id"])

        assert resp["session_id"].startswith("sess_")
        hex_part = resp["session_id"][len("sess_"):]
        assert len(hex_part) >= 32  # >= 128 bits of randomness
        int(hex_part, 16)  # valid hex

    assert len(jtis) == 10
    assert len(session_ids) == 10


def test_valid_token_decodes_successfully():
    resp = create_access_token("carol_hr", "HR", "DEV-CORP-WIN-03", 80.0)
    claims = decode_access_token(resp["access_token"])
    assert claims is not None
    assert claims["sub"] == "carol_hr"


def test_expired_token_rejected(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)
    resp = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 85.0)

    # Advance past ACCESS_TOKEN_EXPIRE_MINUTES
    past_exp = int(fake_now + (config.ACCESS_TOKEN_EXPIRE_MINUTES * 60) + 10)
    # PyJWT validates exp against wall-clock time.time() internally; craft an already-expired token
    expired_payload = {
        "sub": "bob_finance",
        "role": "FINANCE",
        "device_id": "DEV-CORP-WIN-02",
        "session_id": resp["session_id"],
        "jti": "deadbeef" * 4,
        "iss": config.JWT_ISSUER,
        "aud": config.JWT_AUDIENCE,
        "iat": 1_000_000_000,
        "exp": 1_000_000_060,
        "mfa_verified": True,
    }
    expired_token = jwt.encode(expired_payload, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
    assert decode_access_token(expired_token) is None
    assert past_exp > fake_now


def test_tampered_signature_rejected():
    resp = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 85.0)
    parts = resp["access_token"].split(".")
    tampered_sig = parts[2][:-2] + ("AA" if parts[2][-2:] != "AA" else "BB")
    tampered = f"{parts[0]}.{parts[1]}.{tampered_sig}"
    assert decode_access_token(tampered) is None

    wrong_key_token = jwt.encode(
        {
            "sub": "bob_finance",
            "role": "FINANCE",
            "device_id": "DEV-CORP-WIN-02",
            "session_id": resp["session_id"],
            "jti": "abcd" * 8,
            "iss": config.JWT_ISSUER,
            "aud": config.JWT_AUDIENCE,
            "iat": 1_700_000_000,
            "exp": 2_000_000_000,
        },
        "attacker-wrong-secret-key-that-should-fail-1234",
        algorithm=config.JWT_ALGORITHM,
    )
    assert decode_access_token(wrong_key_token) is None


def test_wrong_issuer_and_audience_rejected():
    base = {
        "sub": "bob_finance",
        "role": "FINANCE",
        "device_id": "DEV-CORP-WIN-02",
        "session_id": "sess_" + "a" * 32,
        "jti": "b" * 32,
        "iat": 1_700_000_000,
        "exp": 2_000_000_000,
    }
    bad_iss = jwt.encode(
        {**base, "iss": "evil-issuer", "aud": config.JWT_AUDIENCE},
        config.JWT_SECRET_KEY,
        algorithm=config.JWT_ALGORITHM,
    )
    bad_aud = jwt.encode(
        {**base, "iss": config.JWT_ISSUER, "aud": "evil-audience"},
        config.JWT_SECRET_KEY,
        algorithm=config.JWT_ALGORITHM,
    )
    assert decode_access_token(bad_iss) is None
    assert decode_access_token(bad_aud) is None


def test_missing_required_claims_rejected():
    full_payload = {
        "sub": "bob_finance",
        "role": "FINANCE",
        "device_id": "DEV-CORP-WIN-02",
        "session_id": "sess_" + "a" * 32,
        "jti": "b" * 32,
        "iss": config.JWT_ISSUER,
        "aud": config.JWT_AUDIENCE,
        "iat": 1_700_000_000,
        "exp": 2_000_000_000,
    }
    for missing in ("exp", "iat", "sub", "session_id", "device_id", "jti", "iss", "aud"):
        incomplete = {k: v for k, v in full_payload.items() if k != missing}
        token = jwt.encode(incomplete, config.JWT_SECRET_KEY, algorithm=config.JWT_ALGORITHM)
        assert decode_access_token(token) is None


def test_unsupported_or_altered_algorithms_rejected():
    payload = {
        "sub": "alice_admin",
        "role": "ADMIN",
        "device_id": "DEV-CORP-MAC-01",
        "session_id": "sess_" + "a" * 32,
        "jti": "b" * 32,
        "iss": config.JWT_ISSUER,
        "aud": config.JWT_AUDIENCE,
        "iat": 1_700_000_000,
        "exp": 2_000_000_000,
    }
    alg_none = jwt.encode(payload, None, algorithm="none")
    assert decode_access_token(alg_none) is None

    hs512_token = jwt.encode(payload, config.JWT_SECRET_KEY, algorithm="HS512")
    assert decode_access_token(hs512_token) is None


def test_absolute_session_expiry_enforced(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    resp = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    sid = resp["session_id"]

    # Touch activity repeatedly before absolute expiry -> idle timeout won't trigger
    fake_now += (config.SESSION_IDLE_TIMEOUT_MINUTES * 60) - 60
    assert touch_session_activity(sid) is True

    # Cross absolute expiry
    fake_now += (config.ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    assert get_session(sid) is None
    sess_expired = get_session(sid, include_expired=True)
    assert sess_expired is not None
    assert sess_expired["status"] == "EXPIRED"
    assert sess_expired["active_jti"] is None


def test_idle_timeout_enforced(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    resp = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    sid = resp["session_id"]

    # Just before idle timeout -> still active
    fake_now += (config.SESSION_IDLE_TIMEOUT_MINUTES * 60) - 5
    assert get_session(sid) is not None

    # Past idle timeout without activity -> expired
    fake_now += 10
    assert get_session(sid) is None
    assert ACTIVE_SESSIONS[sid]["status"] == "EXPIRED"


def test_expired_session_cleanup_respects_retention(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    active_resp = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 92.0)
    quarantined_resp = create_access_token("dave_dev", "EMPLOYEE", "DEV-CORP-LINUX-04", 75.0)
    update_session_trust(quarantined_resp["session_id"], 20.0, status="QUARANTINED")

    revoked_resp = create_access_token("carol_hr", "HR", "DEV-CORP-WIN-03", 80.0)
    assert revoke_session(revoked_resp["session_id"], reason="USER_LOGOUT") is True

    # Within retention window: revoked session is retained for audit/history
    fake_now += config.SESSION_CLEANUP_RETENTION_SECONDS - 10
    touch_session_activity(active_resp["session_id"])
    # Keep quarantined session within absolute expiry window
    assert cleanup_expired_sessions() == 0
    assert revoked_resp["session_id"] in ACTIVE_SESSIONS
    assert quarantined_resp["session_id"] in ACTIVE_SESSIONS
    assert active_resp["session_id"] in ACTIVE_SESSIONS

    # Past retention window: revoked session is cleaned up; active & quarantined remain
    fake_now += 20
    removed = cleanup_expired_sessions()
    assert removed >= 1
    assert revoked_resp["session_id"] not in ACTIVE_SESSIONS
    assert active_resp["session_id"] in ACTIVE_SESSIONS
    assert quarantined_resp["session_id"] in ACTIVE_SESSIONS


def test_revocation_sets_status_timestamp_and_reason(monkeypatch):
    fake_now = 1_700_000_500.0
    monkeypatch.setattr(tokens.time, "time", lambda: fake_now)

    resp = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    sid = resp["session_id"]

    assert revoke_session(sid, reason="USER_LOGOUT") is True
    sess = get_session(sid)
    assert sess is not None
    assert sess["status"] == "REVOKED"
    assert sess["revoked_at"] == fake_now
    assert sess["revocation_reason"] == "USER_LOGOUT"
    assert sess["active_jti"] is None
    assert revoke_session("sess_does_not_exist") is False


def test_revoked_session_cannot_be_reactivated_via_update_session_trust():
    resp = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    sid = resp["session_id"]
    revoke_session(sid, reason="COMPROMISED_CREDENTIALS")

    assert update_session_trust(sid, 99.0, status="ACTIVE") is False
    assert update_session_trust(sid, 99.0) is False
    assert ACTIVE_SESSIONS[sid]["status"] == "REVOKED"
    assert ACTIVE_SESSIONS[sid]["current_trust_score"] == 88.0


def test_quarantined_session_cannot_be_reactivated_via_ordinary_trust_update():
    resp = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    sid = resp["session_id"]

    # Moving ACTIVE -> QUARANTINED (as simulator Scenario 4 does) is allowed
    assert update_session_trust(sid, 25.0, status="QUARANTINED") is True
    assert ACTIVE_SESSIONS[sid]["status"] == "QUARANTINED"

    # Attempting to move QUARANTINED -> ACTIVE or STEP_UP_REQUIRED is blocked
    assert update_session_trust(sid, 95.0, status="ACTIVE") is False
    assert update_session_trust(sid, 75.0, status="STEP_UP_REQUIRED") is False
    assert ACTIVE_SESSIONS[sid]["status"] == "QUARANTINED"
    assert ACTIVE_SESSIONS[sid]["current_trust_score"] == 25.0


def test_simulator_compatibility_and_list_active_sessions():
    s1 = create_access_token("bob_finance", "FINANCE", "DEV-CORP-WIN-02", 88.0)
    s2 = create_access_token("alice_admin", "ADMIN", "DEV-CORP-MAC-01", 90.0)
    s3 = create_access_token("carol_hr", "HR", "DEV-CORP-WIN-03", 78.0)

    # Simulator transitions
    assert update_session_trust(s1["session_id"], 58.0, status="STEP_UP_REQUIRED") is True
    assert update_session_trust(s2["session_id"], 30.0, status="QUARANTINED") is True
    assert revoke_session(s3["session_id"], reason="USER_LOGOUT") is True

    # Default list_active_sessions keeps ACTIVE, STEP_UP_REQUIRED, QUARANTINED visible; hides REVOKED
    visible_ids = {s["session_id"] for s in list_active_sessions()}
    assert s1["session_id"] in visible_ids
    assert s2["session_id"] in visible_ids
    assert s3["session_id"] not in visible_ids

    all_ids = {s["session_id"] for s in list_active_sessions(include_inactive=True)}
    assert {s1["session_id"], s2["session_id"], s3["session_id"]}.issubset(all_ids)


def test_jwt_secret_resolution_modes():
    # Production rejects missing, short, or placeholder secrets
    with pytest.raises(RuntimeError):
        config.resolve_jwt_secret(secret="", env="production")
    with pytest.raises(RuntimeError):
        config.resolve_jwt_secret(secret="too-short", env="production")
    with pytest.raises(RuntimeError):
        config.resolve_jwt_secret(secret="ztna_super_secret_enterprise_key_2026_mark2", env="production")

    strong = "A" * 40
    assert config.resolve_jwt_secret(secret=strong, env="production") == strong

    # Development generates ephemeral secret with warning when unset
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        dev_secret_1 = config.resolve_jwt_secret(secret="", env="development")
        dev_secret_2 = config.resolve_jwt_secret(secret="", env="development")
        assert len(dev_secret_1) >= 32
        assert dev_secret_1 != dev_secret_2
        assert len(caught) >= 2
