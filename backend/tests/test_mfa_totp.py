"""
Unit tests for Member 1 Phase 2 Step 2: Genuine RFC 6238 TOTP-based MFA and enrollment.
"""
import base64
import copy
import hashlib
import hmac
from pathlib import Path
import struct
import sys
import urllib.parse

import pytest

# Ensure `backend/` is importable regardless of pytest working directory
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.auth import idp  # noqa: E402
from app.auth.idp import (  # noqa: E402
    TOTP_ISSUER,
    TOTP_PERIOD_SECONDS,
    USERS_DB,
    IdentityProvider,
)


def _test_totp(secret_b32: str, timestamp: float) -> str:
    """Deterministic test-only RFC 6238 HMAC-SHA1 6-digit TOTP generator."""
    key = base64.b32decode(secret_b32, casefold=False)
    step = int(timestamp // TOTP_PERIOD_SECONDS)
    msg = struct.pack(">Q", step)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return f"{code % 1_000_000:06d}"


@pytest.fixture(autouse=True)
def reset_users_db():
    """Restore USERS_DB state before and after each test."""
    snapshot = copy.deepcopy(USERS_DB)
    yield
    USERS_DB.clear()
    USERS_DB.update(snapshot)


def test_valid_six_digit_totp_accepted():
    enrolled = IdentityProvider.enroll_mfa("alice_admin")
    assert enrolled["enrolled"] is True
    ts = 1_700_000_100.0
    code = _test_totp(enrolled["secret"], ts)

    assert IdentityProvider.verify_mfa("alice_admin", code, timestamp=ts) is True


def test_invalid_code_rejected():
    enrolled = IdentityProvider.enroll_mfa("alice_admin")
    ts = 1_700_000_100.0
    valid_code = _test_totp(enrolled["secret"], ts)
    wrong_code = f"{(int(valid_code) + 1) % 1_000_000:06d}"

    assert IdentityProvider.verify_mfa("alice_admin", wrong_code, timestamp=ts) is False


@pytest.mark.parametrize("bad_code", ["", "12345", "1234567", "abcdef", "123 456", "12-345", None, 123456])
def test_invalid_code_format_rejected(bad_code):
    IdentityProvider.enroll_mfa("alice_admin")
    assert IdentityProvider.verify_mfa("alice_admin", bad_code, timestamp=1_700_000_100.0) is False


@pytest.mark.parametrize(
    "bad_secret",
    [
        "NOT_VALID_BASE32_123!",
        "ABCD",  # too short (< 128 bits)
        "lowercasebase32secret234567",
        "JBSWY3DPEHPK3PXP===",  # invalid padding
    ],
)
def test_invalid_base32_secret_rejected(bad_secret):
    USERS_DB["alice_admin"]["mfa_enabled"] = True
    USERS_DB["alice_admin"]["mfa_secret"] = bad_secret
    assert IdentityProvider.verify_mfa("alice_admin", "123456", timestamp=1_700_000_100.0) is False


def test_configured_time_window_handling():
    enrolled = IdentityProvider.enroll_mfa("alice_admin")
    secret = enrolled["secret"]
    base_ts = 1_700_000_100.0  # step N

    # -1 step (-30s) accepted within default window=1
    prev_step_code = _test_totp(secret, base_ts - TOTP_PERIOD_SECONDS)
    assert IdentityProvider.verify_mfa("alice_admin", prev_step_code, timestamp=base_ts) is True

    # +1 step (+30s) accepted on a fresh check
    USERS_DB["alice_admin"]["last_totp_step"] = None
    next_step_code = _test_totp(secret, base_ts + TOTP_PERIOD_SECONDS)
    assert IdentityProvider.verify_mfa("alice_admin", next_step_code, timestamp=base_ts) is True


def test_code_outside_allowed_time_window_rejected():
    enrolled = IdentityProvider.enroll_mfa("alice_admin")
    secret = enrolled["secret"]
    base_ts = 1_700_000_100.0

    # -2 steps (-60s) and +2 steps (+60s) outside window=1
    too_old = _test_totp(secret, base_ts - 2 * TOTP_PERIOD_SECONDS)
    too_new = _test_totp(secret, base_ts + 2 * TOTP_PERIOD_SECONDS)

    assert IdentityProvider.verify_mfa("alice_admin", too_old, timestamp=base_ts, window=1) is False
    assert IdentityProvider.verify_mfa("alice_admin", too_new, timestamp=base_ts, window=1) is False


def test_unknown_username_rejected():
    assert IdentityProvider.verify_mfa("nonexistent_user", "123456", timestamp=1_700_000_100.0) is False
    assert IdentityProvider.verify_mfa("", "123456", timestamp=1_700_000_100.0) is False


def test_mfa_disabled_user_rejected():
    # carol_hr has mfa_enabled=False by default
    assert IdentityProvider.verify_mfa("carol_hr", "123456", timestamp=1_700_000_100.0) is False

    # Even if a valid secret is present while mfa_enabled=False, verification must fail
    USERS_DB["dave_dev"]["mfa_enabled"] = False
    USERS_DB["dave_dev"]["mfa_secret"] = "JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP"
    code = _test_totp(USERS_DB["dave_dev"]["mfa_secret"], 1_700_000_100.0)
    assert IdentityProvider.verify_mfa("dave_dev", code, timestamp=1_700_000_100.0) is False


def test_missing_secret_rejected():
    USERS_DB["alice_admin"]["mfa_enabled"] = True
    USERS_DB["alice_admin"]["mfa_secret"] = None
    assert IdentityProvider.verify_mfa("alice_admin", "123456", timestamp=1_700_000_100.0) is False


def test_same_step_replay_rejected_and_newer_step_accepted():
    enrolled = IdentityProvider.enroll_mfa("bob_finance")
    secret = enrolled["secret"]
    ts_step_1 = 1_700_000_100.0
    code_1 = _test_totp(secret, ts_step_1)

    # First verification succeeds
    assert IdentityProvider.verify_mfa("bob_finance", code_1, timestamp=ts_step_1) is True
    # Replay within the same 30s time step is rejected
    assert IdentityProvider.verify_mfa("bob_finance", code_1, timestamp=ts_step_1 + 5.0) is False

    # Next 30s time step produces a valid new code that is accepted
    ts_step_2 = ts_step_1 + TOTP_PERIOD_SECONDS
    code_2 = _test_totp(secret, ts_step_2)
    assert IdentityProvider.verify_mfa("bob_finance", code_2, timestamp=ts_step_2) is True
    # Replaying older step 1 after step 2 was accepted is also rejected even within window
    assert IdentityProvider.verify_mfa("bob_finance", code_1, timestamp=ts_step_2) is False


def test_enrollment_generates_valid_160_bit_base32_secret_and_uri():
    res = IdentityProvider.enroll_mfa("carol_hr")
    assert res["enrolled"] is True
    assert res["issuer"] == TOTP_ISSUER

    raw = base64.b32decode(res["secret"], casefold=False)
    assert len(raw) >= 20  # >= 160 bits

    parsed = urllib.parse.urlparse(res["provisioning_uri"])
    assert parsed.scheme == "otpauth"
    assert parsed.netloc == "totp"
    assert parsed.path == f"/{TOTP_ISSUER}:carol_hr"

    qs = urllib.parse.parse_qs(parsed.query)
    assert qs["secret"] == [res["secret"]]
    assert qs["issuer"] == [TOTP_ISSUER]
    assert qs["digits"] == ["6"]
    assert qs["period"] == ["30"]


def test_enrollment_uri_safely_encodes_special_username():
    special_user = "alice+sec@corp.local"
    USERS_DB[special_user] = copy.deepcopy(USERS_DB["carol_hr"])
    USERS_DB[special_user]["username"] = special_user
    USERS_DB[special_user]["mfa_enabled"] = False
    USERS_DB[special_user]["mfa_secret"] = None

    res = IdentityProvider.enroll_mfa(special_user)
    assert res["enrolled"] is True
    parsed = urllib.parse.urlparse(res["provisioning_uri"])
    assert parsed.path == f"/{TOTP_ISSUER}:alice%2Bsec%40corp.local"


def test_existing_valid_enrolled_secret_not_silently_rotated():
    first = IdentityProvider.enroll_mfa("carol_hr")
    assert first["enrolled"] is True
    original_secret = USERS_DB["carol_hr"]["mfa_secret"]

    second = IdentityProvider.enroll_mfa("carol_hr")
    assert second["enrolled"] is False
    assert second["reason"] == "ALREADY_ENROLLED"
    assert "secret" not in second
    assert "provisioning_uri" not in second
    assert USERS_DB["carol_hr"]["mfa_secret"] == original_secret


def test_invalid_placeholder_secrets_rejected_and_migrated_on_enroll():
    # Default demo accounts initially hold non-Base32 placeholder secrets
    assert IdentityProvider.verify_mfa("alice_admin", "123456", timestamp=1_700_000_100.0) is False
    assert IdentityProvider.verify_mfa("bob_finance", "999999", timestamp=1_700_000_100.0) is False

    # Even a naive check cannot verify against placeholder secrets
    assert idp._decode_totp_secret(USERS_DB["alice_admin"]["mfa_secret"]) is None
    assert idp._decode_totp_secret(USERS_DB["bob_finance"]["mfa_secret"]) is None

    # Enrollment safely migrates placeholder secret to a real 160-bit Base32 secret
    migrated = IdentityProvider.enroll_mfa("alice_admin")
    assert migrated["enrolled"] is True
    assert migrated["migrated_placeholder"] is True
    code = _test_totp(migrated["secret"], 1_700_000_100.0)
    assert IdentityProvider.verify_mfa("alice_admin", code, timestamp=1_700_000_100.0) is True


def test_permanent_hardcoded_bypasses_removed_and_secrets_never_exposed_on_login():
    enrolled = IdentityProvider.enroll_mfa("alice_admin")
    ts = 1_700_000_100.0
    # Ensure test timestamp doesn't coincidentally produce 123456 or 999999
    real_code = _test_totp(enrolled["secret"], ts)
    if real_code in ("123456", "999999"):
        ts += TOTP_PERIOD_SECONDS * 2

    assert IdentityProvider.verify_mfa("alice_admin", "123456", timestamp=ts) is False
    assert IdentityProvider.verify_mfa("alice_admin", "999999", timestamp=ts) is False

    auth_res = IdentityProvider.authenticate("alice_admin", "AdminPass2026!")
    assert auth_res["authenticated"] is True
    assert "mfa_secret" not in auth_res
    assert "last_totp_step" not in auth_res
