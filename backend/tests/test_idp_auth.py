"""
Unit tests for Member 1 Phase 1: Identity Provider password security & authentication.
"""
import copy
import hashlib
from pathlib import Path
import sys

import pytest

# Ensure `backend/` is importable regardless of pytest working directory
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.auth import idp  # noqa: E402
from app.auth.idp import (  # noqa: E402
    GENERIC_AUTH_ERROR,
    LOCKOUT_DURATION_SECONDS,
    MAX_FAILED_ATTEMPTS,
    USERS_DB,
    IdentityProvider,
    hash_pw,
    verify_pw,
)


@pytest.fixture(autouse=True)
def reset_users_db():
    """Restore USERS_DB state before and after each test so tests remain isolated."""
    snapshot = copy.deepcopy(USERS_DB)
    yield
    USERS_DB.clear()
    USERS_DB.update(snapshot)


@pytest.mark.parametrize(
    "username,password,expected_role,expected_mfa",
    [
        ("alice_admin", "AdminPass2026!", "ADMIN", True),
        ("bob_finance", "FinancePass2026!", "FINANCE", True),
        ("carol_hr", "HRPass2026!", "HR", False),
        ("dave_dev", "DevPass2026!", "EMPLOYEE", False),
        ("mallory_attacker", "RoguePass2026!", "GUEST", False),
    ],
)
def test_correct_password_authentication(username, password, expected_role, expected_mfa):
    result = IdentityProvider.authenticate(username, password)
    assert result["authenticated"] is True
    assert result["username"] == username
    assert result["role"] == expected_role
    assert result["mfa_required"] is expected_mfa
    assert "assigned_device_id" in result
    assert USERS_DB[username]["failed_attempts"] == 0
    assert USERS_DB[username]["locked_until"] == 0


def test_incorrect_password_rejection_and_cross_account_isolation():
    res_wrong = IdentityProvider.authenticate("alice_admin", "WrongPassword!")
    assert res_wrong["authenticated"] is False
    assert res_wrong["reason"] == "INVALID_PASSWORD"
    assert res_wrong["error"] == GENERIC_AUTH_ERROR

    # Another user's valid password must not authenticate a different account
    res_cross = IdentityProvider.authenticate("bob_finance", "AdminPass2026!")
    assert res_cross["authenticated"] is False
    assert res_cross["reason"] == "INVALID_PASSWORD"
    assert res_cross["error"] == GENERIC_AUTH_ERROR


@pytest.mark.parametrize("username", list(USERS_DB.keys()))
def test_universal_password_bypass_removed(username):
    result = IdentityProvider.authenticate(username, "password123")
    assert result["authenticated"] is False
    assert result["reason"] == "INVALID_PASSWORD"
    assert result["error"] == GENERIC_AUTH_ERROR


def test_password_hash_verification_and_argon2id_format():
    pw = "StrongEnterprisePass!2026"
    hashed = hash_pw(pw)

    assert hashed.startswith("$argon2id$")
    assert pw not in hashed

    is_valid, needs_rehash = verify_pw(pw, hashed)
    assert is_valid is True
    assert needs_rehash is False

    is_invalid, needs_rehash_bad = verify_pw("WrongPass!", hashed)
    assert is_invalid is False
    assert needs_rehash_bad is False

    assert verify_pw("", hashed) == (False, False)
    assert verify_pw(pw, "not_a_valid_hash") == (False, False)


def test_unique_salts_for_identical_passwords():
    pw = "IdenticalPassword2026!"
    hash_1 = hash_pw(pw)
    hash_2 = hash_pw(pw)

    assert hash_1 != hash_2
    # Argon2 PHC string format: $argon2id$v=19$m=...,t=...,p=...$<salt>$<hash>
    salt_1 = hash_1.split("$")[4]
    salt_2 = hash_2.split("$")[4]
    assert salt_1 != salt_2

    assert verify_pw(pw, hash_1)[0] is True
    assert verify_pw(pw, hash_2)[0] is True


def test_legacy_sha256_password_migration():
    legacy_pw = "LegacyMigrationPass2026!"
    legacy_hash = hashlib.sha256(legacy_pw.encode("utf-8")).hexdigest()
    USERS_DB["dave_dev"]["password_hash"] = legacy_hash

    # Wrong password against legacy hash must fail without upgrading hash
    bad_res = IdentityProvider.authenticate("dave_dev", "NotTheLegacyPass")
    assert bad_res["authenticated"] is False
    assert bad_res["reason"] == "INVALID_PASSWORD"
    assert USERS_DB["dave_dev"]["password_hash"] == legacy_hash

    # Valid password succeeds and transparently migrates stored hash to Argon2id
    ok_res = IdentityProvider.authenticate("dave_dev", legacy_pw)
    assert ok_res["authenticated"] is True
    migrated_hash = USERS_DB["dave_dev"]["password_hash"]
    assert migrated_hash != legacy_hash
    assert migrated_hash.startswith("$argon2id$")

    # Subsequent authentication works using the migrated Argon2id hash
    second_res = IdentityProvider.authenticate("dave_dev", legacy_pw)
    assert second_res["authenticated"] is True


def test_three_attempt_account_lockout():
    for attempt in range(1, MAX_FAILED_ATTEMPTS):
        res = IdentityProvider.authenticate("alice_admin", f"bad_pw_{attempt}")
        assert res["authenticated"] is False
        assert res["reason"] == "INVALID_PASSWORD"
        assert res["error"] == GENERIC_AUTH_ERROR

    # 3rd consecutive failure triggers 60-second lockout
    res_3 = IdentityProvider.authenticate("alice_admin", "bad_pw_3")
    assert res_3["authenticated"] is False
    assert res_3["reason"] == "BRUTE_FORCE_LOCKOUT"
    assert res_3["error"] == GENERIC_AUTH_ERROR
    assert USERS_DB["alice_admin"]["locked_until"] > 0

    # Even the valid password is rejected while the account is locked
    res_locked = IdentityProvider.authenticate("alice_admin", "AdminPass2026!")
    assert res_locked["authenticated"] is False
    assert res_locked["reason"] == "ACCOUNT_LOCKED"
    assert res_locked["error"] == GENERIC_AUTH_ERROR


def test_lockout_expiry(monkeypatch):
    fake_now = 1_700_000_000.0
    monkeypatch.setattr(idp.time, "time", lambda: fake_now)

    for _ in range(MAX_FAILED_ATTEMPTS):
        IdentityProvider.authenticate("bob_finance", "wrong_pass")

    # Still locked at +59s
    fake_now += LOCKOUT_DURATION_SECONDS - 1
    still_locked = IdentityProvider.authenticate("bob_finance", "FinancePass2026!")
    assert still_locked["authenticated"] is False
    assert still_locked["reason"] == "ACCOUNT_LOCKED"

    # Unlocked at +60s -> valid password succeeds and counters reset
    fake_now += 2
    unlocked_res = IdentityProvider.authenticate("bob_finance", "FinancePass2026!")
    assert unlocked_res["authenticated"] is True
    assert USERS_DB["bob_finance"]["failed_attempts"] == 0
    assert USERS_DB["bob_finance"]["locked_until"] == 0


def test_unknown_username_prevents_enumeration():
    unknown_res = IdentityProvider.authenticate("nonexistent_user", "AnyPassword!")
    wrong_pw_res = IdentityProvider.authenticate("alice_admin", "AnyPassword!")

    assert unknown_res["authenticated"] is False
    assert unknown_res["reason"] == "USER_NOT_FOUND"
    assert "internal_reason" in unknown_res
    assert unknown_res["error"] == GENERIC_AUTH_ERROR
    # External error message must be indistinguishable from a wrong-password failure
    assert unknown_res["error"] == wrong_pw_res["error"]

    # Empty or invalid username types also fail safely with the same external error
    empty_res = IdentityProvider.authenticate("", "AnyPassword!")
    assert empty_res["authenticated"] is False
    assert empty_res["error"] == GENERIC_AUTH_ERROR
