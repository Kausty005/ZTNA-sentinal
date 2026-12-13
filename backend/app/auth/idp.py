"""
Identity Provider (IdP) module for Zero Trust Network Access.
Provides user identity, credentials, roles, MFA, and lockout tracking.
"""
from typing import Dict, Any, Optional, Tuple
import base64
import hashlib
import hmac
import math
import re
import secrets
import struct
import threading
import time
import urllib.parse
from argon2 import PasswordHasher, Type
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from ..config import MFA_TOTP_WINDOW

MAX_FAILED_ATTEMPTS = 3
LOCKOUT_DURATION_SECONDS = 60
GENERIC_AUTH_ERROR = "Invalid username or password"

TOTP_DIGITS = 6
TOTP_PERIOD_SECONDS = 30
TOTP_ISSUER = "ZTNASentinel"
TOTP_SECRET_BYTES = 20  # 160 bits of entropy
PENDING_MFA_ENROLLMENT_TTL_SECONDS = 300
_TOTP_CODE_RE = re.compile(r"^\d{6}$")
_BASE32_SECRET_RE = re.compile(r"^[A-Z2-7]+={0,6}$")
_MFA_LOCK = threading.Lock()

# Argon2id password hasher (unique cryptographic salt generated automatically per hash)
PASSWORD_HASHER = PasswordHasher(type=Type.ID)
_LEGACY_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def hash_pw(pw: str) -> str:
    """Hash a password using Argon2id with an automatically generated unique salt."""
    if not isinstance(pw, str) or not pw:
        raise ValueError("Password must be a non-empty string")
    return PASSWORD_HASHER.hash(pw)


# Precomputed dummy Argon2id hash to equalize timing when username does not exist
_DUMMY_PASSWORD_HASH = hash_pw("__ztna_dummy_constant_time_sentinel__")


def _is_legacy_sha256_hash(stored_hash: str) -> bool:
    return bool(isinstance(stored_hash, str) and _LEGACY_SHA256_RE.fullmatch(stored_hash))


def verify_pw(pw: str, stored_hash: str) -> Tuple[bool, bool]:
    """
    Verify a password against an Argon2id hash (or legacy SHA-256 hex hash during migration).
    Returns (is_valid, needs_rehash).
    """
    if not isinstance(pw, str) or not pw or not isinstance(stored_hash, str) or not stored_hash:
        return False, False

    if stored_hash.startswith("$argon2"):
        try:
            PASSWORD_HASHER.verify(stored_hash, pw)
            return True, PASSWORD_HASHER.check_needs_rehash(stored_hash)
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False, False

    if _is_legacy_sha256_hash(stored_hash):
        candidate_digest = hashlib.sha256(pw.encode("utf-8")).hexdigest()
        if hmac.compare_digest(candidate_digest, stored_hash):
            return True, True
        return False, False

    return False, False


def _dummy_verify(pw: Any) -> None:
    """Run an Argon2id verification against a dummy hash to reduce timing side channels."""
    candidate = pw if isinstance(pw, str) and pw else "__ztna_dummy_mismatch__"
    try:
        PASSWORD_HASHER.verify(_DUMMY_PASSWORD_HASH, candidate)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        pass


def _decode_totp_secret(secret: Any) -> Optional[bytes]:
    """Validate and decode an RFC 4648 Base32 TOTP secret (>= 128 bits). Rejects placeholders."""
    if not isinstance(secret, str) or not secret:
        return None
    if not _BASE32_SECRET_RE.fullmatch(secret):
        return None
    try:
        decoded = base64.b32decode(secret, casefold=False)
    except (ValueError, TypeError):
        return None
    if len(decoded) < 16:
        return None
    return decoded


def _generate_totp_secret() -> str:
    """Generate a cryptographically random 160-bit Base32 TOTP secret (without padding)."""
    raw = secrets.token_bytes(TOTP_SECRET_BYTES)
    return base64.b32encode(raw).decode("ascii").rstrip("=")


def _compute_totp_for_step(key_bytes: bytes, step: int, digits: int = TOTP_DIGITS) -> str:
    """Compute an RFC 6238 / RFC 4226 HMAC-SHA1 OTP string for a given time-step counter."""
    if step < 0:
        raise ValueError("TOTP time step must be non-negative")
    msg = struct.pack(">Q", step)
    digest = hmac.new(key_bytes, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code_int = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return f"{code_int % (10 ** digits):0{digits}d}"


def _build_totp_provisioning_uri(username: str, secret: str) -> str:
    """Build an otpauth://totp/ URI compatible with standard authenticator apps."""
    encoded_issuer = urllib.parse.quote(TOTP_ISSUER, safe="")
    encoded_user = urllib.parse.quote(username, safe="")
    label = f"{encoded_issuer}:{encoded_user}"
    params = urllib.parse.urlencode(
        {
            "secret": secret,
            "issuer": TOTP_ISSUER,
            "algorithm": "SHA1",
            "digits": str(TOTP_DIGITS),
            "period": str(TOTP_PERIOD_SECONDS),
        }
    )
    return f"otpauth://totp/{label}?{params}"

def _match_totp_step(
    key_bytes: bytes,
    mfa_code: str,
    now: float,
    allowed_window: int,
) -> Optional[int]:
    """Return the matching RFC 6238 time step within +/- allowed_window, or None."""
    if not isinstance(mfa_code, str) or not _TOTP_CODE_RE.fullmatch(mfa_code) or now < 0:
        return None
    current_step = int(math.floor(now / TOTP_PERIOD_SECONDS))
    matched_step: Optional[int] = None
    for offset in range(-allowed_window, allowed_window + 1):
        candidate_step = current_step + offset
        if candidate_step < 0:
            continue
        expected_code = _compute_totp_for_step(key_bytes, candidate_step)
        if hmac.compare_digest(expected_code, mfa_code) and matched_step is None:
            matched_step = candidate_step
    return matched_step


# Predefined Enterprise Users
USERS_DB: Dict[str, Dict[str, Any]] = {
    "alice_admin": {
        "username": "alice_admin",
        "name": "Alice Montgomery",
        "email": "alice.admin@corp.ztna.local",
        "password_hash": hash_pw("AdminPass2026!"),
        "role": "ADMIN",
        "department": "Security Operations",
        "mfa_enabled": True,
        "mfa_secret": "SECURE_ADMIN_MFA_KEY_123",
        "assigned_device_id": "DEV-CORP-MAC-01",
        "clearance_level": "TOP_SECRET",
        "failed_attempts": 0,
        "locked_until": 0,
        "last_totp_step": None,
        "pending_mfa_secret": None,
        "pending_mfa_expires_at": None,
        "pending_mfa_session_id": None
    },
    "bob_finance": {
        "username": "bob_finance",
        "name": "Robert Chen",
        "email": "bob.finance@corp.ztna.local",
        "password_hash": hash_pw("FinancePass2026!"),
        "role": "FINANCE",
        "department": "Treasury & Finance",
        "mfa_enabled": True,
        "mfa_secret": "SECURE_FIN_MFA_KEY_456",
        "assigned_device_id": "DEV-CORP-WIN-02",
        "clearance_level": "CONFIDENTIAL",
        "failed_attempts": 0,
        "locked_until": 0,
        "last_totp_step": None,
        "pending_mfa_secret": None,
        "pending_mfa_expires_at": None,
        "pending_mfa_session_id": None
    },
    "carol_hr": {
        "username": "carol_hr",
        "name": "Carol Jenkins",
        "email": "carol.hr@corp.ztna.local",
        "password_hash": hash_pw("HRPass2026!"),
        "role": "HR",
        "department": "People & Operations",
        "mfa_enabled": False,
        "mfa_secret": None,
        "assigned_device_id": "DEV-CORP-WIN-03",
        "clearance_level": "RESTRICTED",
        "failed_attempts": 0,
        "locked_until": 0,
        "last_totp_step": None,
        "pending_mfa_secret": None,
        "pending_mfa_expires_at": None,
        "pending_mfa_session_id": None
    },
    "dave_dev": {
        "username": "dave_dev",
        "name": "Dave Patel",
        "email": "dave.dev@corp.ztna.local",
        "password_hash": hash_pw("DevPass2026!"),
        "role": "EMPLOYEE",
        "department": "Software Engineering",
        "mfa_enabled": False,
        "mfa_secret": None,
        "assigned_device_id": "DEV-CORP-LINUX-04",
        "clearance_level": "INTERNAL",
        "failed_attempts": 0,
        "locked_until": 0,
        "last_totp_step": None,
        "pending_mfa_secret": None,
        "pending_mfa_expires_at": None,
        "pending_mfa_session_id": None
    },
    "mallory_attacker": {
        "username": "mallory_attacker",
        "name": "Compromised Account",
        "email": "mallory.rogue@external.net",
        "password_hash": hash_pw("RoguePass2026!"),
        "role": "GUEST",
        "department": "External Contractor",
        "mfa_enabled": False,
        "mfa_secret": None,
        "assigned_device_id": "DEV-ROGUE-UNMANAGED",
        "clearance_level": "PUBLIC",
        "failed_attempts": 0,
        "locked_until": 0,
        "last_totp_step": None,
        "pending_mfa_secret": None,
        "pending_mfa_expires_at": None,
        "pending_mfa_session_id": None
    }
}

class IdentityProvider:
    @staticmethod
    def authenticate(username: str, password: str) -> Dict[str, Any]:
        user = USERS_DB.get(username) if isinstance(username, str) and username else None
        if not user:
            _dummy_verify(password)
            return {
                "authenticated": False,
                "error": GENERIC_AUTH_ERROR,
                "reason": "USER_NOT_FOUND",
                "internal_reason": "Authentication failed: unknown username",
            }

        now = time.time()
        if user["locked_until"] > now:
            _dummy_verify(password)
            remaining = max(1, int(user["locked_until"] - now))
            return {
                "authenticated": False,
                "error": GENERIC_AUTH_ERROR,
                "reason": "ACCOUNT_LOCKED",
                "internal_reason": f"Account locked due to consecutive failed logins. Try again in {remaining}s",
            }

        # Reset expired lockout counters once the lockout period has elapsed
        if user["locked_until"] > 0:
            user["locked_until"] = 0
            user["failed_attempts"] = 0

        is_correct_password, needs_rehash = verify_pw(password, user.get("password_hash", ""))
        if not is_correct_password:
            user["failed_attempts"] += 1
            if user["failed_attempts"] >= MAX_FAILED_ATTEMPTS:
                user["locked_until"] = now + LOCKOUT_DURATION_SECONDS
                return {
                    "authenticated": False,
                    "error": GENERIC_AUTH_ERROR,
                    "reason": "BRUTE_FORCE_LOCKOUT",
                    "internal_reason": (
                        f"Account locked: {MAX_FAILED_ATTEMPTS} consecutive authentication failures detected"
                    ),
                }
            return {
                "authenticated": False,
                "error": GENERIC_AUTH_ERROR,
                "reason": "INVALID_PASSWORD",
                "internal_reason": (
                    f"Invalid credentials. Attempt {user['failed_attempts']}/{MAX_FAILED_ATTEMPTS}"
                ),
            }

        # Upgrade legacy SHA-256 or outdated Argon2id hashes transparently on valid login
        if needs_rehash:
            user["password_hash"] = hash_pw(password)

        # Reset failed attempts on success
        user["failed_attempts"] = 0
        user["locked_until"] = 0

        return {
            "authenticated": True,
            "username": user["username"],
            "name": user["name"],
            "role": user["role"],
            "department": user["department"],
            "mfa_required": user["mfa_enabled"],
            "clearance_level": user["clearance_level"],
            "assigned_device_id": user["assigned_device_id"]
        }

    @staticmethod
    def enroll_mfa(username: str, secret_override: Optional[str] = None) -> Dict[str, Any]:
        """
        Enroll a user in RFC 6238 TOTP MFA or migrate an invalid placeholder secret.
        Does not silently rotate an already valid enrolled secret.
        """
        with _MFA_LOCK:
            user = USERS_DB.get(username) if isinstance(username, str) and username else None
            if not user:
                return {
                    "enrolled": False,
                    "username": username,
                    "error": "User not found",
                    "reason": "USER_NOT_FOUND",
                }

            existing_secret = user.get("mfa_secret")
            if user.get("mfa_enabled") and _decode_totp_secret(existing_secret) is not None:
                return {
                    "enrolled": False,
                    "username": username,
                    "error": "MFA is already enrolled with a valid secret",
                    "reason": "ALREADY_ENROLLED",
                }

            migrated_placeholder = bool(existing_secret) and _decode_totp_secret(existing_secret) is None
            if secret_override is not None:
                if _decode_totp_secret(secret_override) is None:
                    return {
                        "enrolled": False,
                        "username": username,
                        "error": "Invalid Base32 TOTP secret override",
                        "reason": "INVALID_SECRET",
                    }
                new_secret = secret_override
            else:
                new_secret = _generate_totp_secret()
            user["mfa_secret"] = new_secret
            user["mfa_enabled"] = True
            user["last_totp_step"] = None
            user["pending_mfa_secret"] = None
            user["pending_mfa_expires_at"] = None
            user["pending_mfa_session_id"] = None
            provisioning_uri = _build_totp_provisioning_uri(username, new_secret)

            return {
                "enrolled": True,
                "username": username,
                "secret": new_secret,
                "provisioning_uri": provisioning_uri,
                "issuer": TOTP_ISSUER,
                "migrated_placeholder": migrated_placeholder,
            }

    @staticmethod
    def begin_mfa_enrollment(
        username: str,
        *,
        session_id: Optional[str] = None,
        timestamp: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Generate a bounded-TTL, session-bound pending TOTP secret without activating MFA
        or altering an active enrolled secret. Must be confirmed before becoming active.
        """
        now = time.time() if timestamp is None else float(timestamp)
        with _MFA_LOCK:
            user = USERS_DB.get(username) if isinstance(username, str) and username else None
            if not user:
                return {
                    "pending": False,
                    "username": username,
                    "error": "User not found",
                    "reason": "USER_NOT_FOUND",
                }

            existing_secret = user.get("mfa_secret")
            if user.get("mfa_enabled") and _decode_totp_secret(existing_secret) is not None:
                return {
                    "pending": False,
                    "username": username,
                    "error": "MFA is already enrolled with a valid secret",
                    "reason": "ALREADY_ENROLLED",
                }

            # Clear expired pending enrollment before evaluating active pending state
            pending_expires_at = user.get("pending_mfa_expires_at")
            if pending_expires_at is not None and now >= pending_expires_at:
                user["pending_mfa_secret"] = None
                user["pending_mfa_expires_at"] = None
                user["pending_mfa_session_id"] = None

            # Prevent another session from hijacking or overwriting an active pending enrollment
            existing_pending_session = user.get("pending_mfa_session_id")
            if (
                user.get("pending_mfa_secret")
                and existing_pending_session is not None
                and session_id is not None
                and existing_pending_session != session_id
            ):
                return {
                    "pending": False,
                    "username": username,
                    "error": "An active MFA enrollment is already pending in another session",
                    "reason": "ENROLLMENT_IN_PROGRESS",
                }

            migrated_placeholder = bool(existing_secret) and _decode_totp_secret(existing_secret) is None
            pending_secret = _generate_totp_secret()
            user["pending_mfa_secret"] = pending_secret
            user["pending_mfa_expires_at"] = now + PENDING_MFA_ENROLLMENT_TTL_SECONDS
            user["pending_mfa_session_id"] = session_id
            provisioning_uri = _build_totp_provisioning_uri(username, pending_secret)

            return {
                "pending": True,
                "username": username,
                "secret": pending_secret,
                "provisioning_uri": provisioning_uri,
                "issuer": TOTP_ISSUER,
                "expires_in": PENDING_MFA_ENROLLMENT_TTL_SECONDS,
                "migrated_placeholder": migrated_placeholder,
            }

    @staticmethod
    def confirm_mfa_enrollment(
        username: str,
        mfa_code: str,
        *,
        session_id: Optional[str] = None,
        timestamp: Optional[float] = None,
        window: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Activate a pending MFA secret after verifying session binding, TTL,
        and a valid 6-digit TOTP code generated from the pending secret.
        """
        if not isinstance(username, str) or not username:
            return {"confirmed": False, "error": "Invalid user", "reason": "USER_NOT_FOUND"}

        now = time.time() if timestamp is None else float(timestamp)
        allowed_window = MFA_TOTP_WINDOW if window is None else max(0, int(window))

        with _MFA_LOCK:
            user = USERS_DB.get(username)
            if not user:
                return {"confirmed": False, "error": "User not found", "reason": "USER_NOT_FOUND"}

            if user.get("mfa_enabled") and _decode_totp_secret(user.get("mfa_secret")) is not None:
                user["pending_mfa_secret"] = None
                user["pending_mfa_expires_at"] = None
                user["pending_mfa_session_id"] = None
                return {
                    "confirmed": False,
                    "error": "MFA is already enrolled with a valid secret",
                    "reason": "ALREADY_ENROLLED",
                }

            pending_secret = user.get("pending_mfa_secret")
            pending_expires_at = user.get("pending_mfa_expires_at")
            pending_session_id = user.get("pending_mfa_session_id")

            key_bytes = _decode_totp_secret(pending_secret)
            if key_bytes is None:
                return {
                    "confirmed": False,
                    "error": "No pending MFA enrollment found",
                    "reason": "NO_PENDING_ENROLLMENT",
                }

            if pending_expires_at is not None and now >= pending_expires_at:
                user["pending_mfa_secret"] = None
                user["pending_mfa_expires_at"] = None
                user["pending_mfa_session_id"] = None
                return {
                    "confirmed": False,
                    "error": "Pending MFA enrollment has expired; start enrollment again",
                    "reason": "PENDING_ENROLLMENT_EXPIRED",
                }

            if pending_session_id is not None and session_id != pending_session_id:
                return {
                    "confirmed": False,
                    "error": "MFA enrollment must be confirmed from the initiating session",
                    "reason": "SESSION_MISMATCH",
                }

            matched_step = _match_totp_step(key_bytes, mfa_code, now, allowed_window)
            if matched_step is None:
                return {
                    "confirmed": False,
                    "error": "Invalid MFA confirmation code",
                    "reason": "INVALID_CODE",
                }

            user["mfa_secret"] = pending_secret
            user["mfa_enabled"] = True
            user["last_totp_step"] = matched_step
            user["pending_mfa_secret"] = None
            user["pending_mfa_expires_at"] = None
            user["pending_mfa_session_id"] = None
            return {
                "confirmed": True,
                "username": username,
                "mfa_enabled": True,
            }

    @staticmethod
    def verify_mfa(
        username: str,
        mfa_code: str,
        *,
        timestamp: Optional[float] = None,
        window: Optional[int] = None,
    ) -> bool:
        """
        Verify a 6-digit RFC 6238 TOTP code with configurable window and replay protection.
        Rejects unknown users, disabled MFA, missing/invalid secrets, and replayed steps.
        """
        if not isinstance(username, str) or not username:
            return False
        if not isinstance(mfa_code, str) or not _TOTP_CODE_RE.fullmatch(mfa_code):
            return False

        now = time.time() if timestamp is None else float(timestamp)
        if now < 0:
            return False
        allowed_window = MFA_TOTP_WINDOW if window is None else max(0, int(window))

        with _MFA_LOCK:
            user = USERS_DB.get(username)
            if not user or not user.get("mfa_enabled"):
                return False

            key_bytes = _decode_totp_secret(user.get("mfa_secret"))
            if key_bytes is None:
                return False

            matched_step = _match_totp_step(key_bytes, mfa_code, now, allowed_window)
            if matched_step is None:
                return False

            last_step = user.get("last_totp_step")
            if last_step is not None and matched_step <= last_step:
                return False

            user["last_totp_step"] = matched_step
            return True

    @staticmethod
    def get_user(username: str) -> Optional[Dict[str, Any]]:
        return USERS_DB.get(username)

    @staticmethod
    def get_public_profile(username: str) -> Optional[Dict[str, Any]]:
        """Return strictly allowlisted non-sensitive profile fields for a user."""
        user = USERS_DB.get(username) if isinstance(username, str) and username else None
        if not user:
            return None
        return {
            "username": user["username"],
            "name": user["name"],
            "role": user["role"],
            "department": user["department"],
            "clearance_level": user["clearance_level"],
            "mfa_enabled": bool(user["mfa_enabled"]),
            "assigned_device_id": user["assigned_device_id"],
        }

    @staticmethod
    def list_users() -> list:
        """Return allowlisted directory profiles without password, MFA, or lockout internals."""
        return [
            profile
            for username in USERS_DB
            if (profile := IdentityProvider.get_public_profile(username)) is not None
        ]
