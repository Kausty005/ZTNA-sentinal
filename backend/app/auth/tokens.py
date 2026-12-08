"""
JWT and Session token management for Zero Trust Architecture.
Tokens are bound cryptographically to Device IDs, JTI, and Session states.
"""
from typing import Dict, Any, Optional
import hashlib
import hmac
import secrets
import threading
import time
import jwt
from ..config import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    JWT_ALGORITHM,
    JWT_AUDIENCE,
    JWT_ISSUER,
    JWT_SECRET_KEY,
    SESSION_CLEANUP_RETENTION_SECONDS,
    SESSION_IDLE_TIMEOUT_MINUTES,
    WS_TICKET_TTL_SECONDS,
)

# In-memory Active Session Store
ACTIVE_SESSIONS: Dict[str, Dict[str, Any]] = {}
# Private store mapping SHA-256 ticket digests -> single-use WebSocket ticket metadata
_WS_TICKETS: Dict[str, Dict[str, Any]] = {}

_REQUIRED_JWT_CLAIMS = ["exp", "iat", "sub", "session_id", "device_id", "jti", "iss", "aud"]
_TERMINAL_SESSION_STATUSES = {"REVOKED", "EXPIRED"}
_SESSION_LOCK = threading.RLock()


def _hash_ws_ticket(ticket: str) -> str:
    return hashlib.sha256(ticket.encode("utf-8")).hexdigest()


def _cleanup_expired_ws_tickets_locked(now: Optional[float] = None) -> int:
    """Remove expired WebSocket tickets while holding _SESSION_LOCK."""
    current_time = time.time() if now is None else now
    expired_hashes = [
        ticket_hash
        for ticket_hash, record in _WS_TICKETS.items()
        if current_time >= float(record.get("expires_at", 0.0))
    ]
    for ticket_hash in expired_hashes:
        _WS_TICKETS.pop(ticket_hash, None)
    return len(expired_hashes)


def _revoke_ws_tickets_for_session_locked(session_id: Optional[str]) -> int:
    """Invalidate all outstanding WebSocket tickets bound to a session while holding _SESSION_LOCK."""
    if not session_id:
        return 0
    matching_hashes = [
        ticket_hash
        for ticket_hash, record in _WS_TICKETS.items()
        if record.get("session_id") == session_id
    ]
    for ticket_hash in matching_hashes:
        _WS_TICKETS.pop(ticket_hash, None)
    return len(matching_hashes)


def is_session_expired(session: Dict[str, Any], now: Optional[float] = None) -> bool:
    """Return True if a session has reached its absolute expiry or idle timeout."""
    if not session:
        return True
    if session.get("status") == "EXPIRED":
        return True
    current_time = time.time() if now is None else now
    expires_at = session.get("expires_at")
    if expires_at is not None and current_time >= expires_at:
        return True
    idle_timeout_at = session.get("idle_timeout_at")
    if idle_timeout_at is not None and current_time >= idle_timeout_at:
        return True
    return False


def _mark_session_expired(session: Dict[str, Any], now: Optional[float] = None) -> None:
    """Transition an expired non-revoked session into EXPIRED state."""
    current_time = time.time() if now is None else now
    with _SESSION_LOCK:
        if session.get("status") not in _TERMINAL_SESSION_STATUSES:
            session["status"] = "EXPIRED"
            session["expired_at"] = current_time
            session["active_jti"] = None
            _revoke_ws_tickets_for_session_locked(session.get("session_id"))


def cleanup_expired_sessions(retention_seconds: Optional[float] = None) -> int:
    """
    Mark expired sessions and remove EXPIRED/REVOKED sessions whose retention period has elapsed.
    Active, STEP_UP_REQUIRED, and QUARANTINED sessions are preserved for monitoring/audit.
    """
    retention = SESSION_CLEANUP_RETENTION_SECONDS if retention_seconds is None else retention_seconds
    now = time.time()
    with _SESSION_LOCK:
        _cleanup_expired_ws_tickets_locked(now=now)
        to_delete = []

        for sid, sess in list(ACTIVE_SESSIONS.items()):
            if is_session_expired(sess, now=now):
                _mark_session_expired(sess, now=now)

            status = sess.get("status")
            ended_at: Optional[float] = None
            if status == "EXPIRED":
                candidates = [t for t in (sess.get("expired_at"), sess.get("expires_at"), sess.get("idle_timeout_at")) if t is not None]
                ended_at = min(candidates) if candidates else sess.get("last_activity")
            elif status == "REVOKED":
                ended_at = sess.get("revoked_at") or sess.get("last_activity")

            if ended_at is not None and (now - ended_at) >= retention:
                to_delete.append(sid)

        for sid in to_delete:
            ACTIVE_SESSIONS.pop(sid, None)
            _revoke_ws_tickets_for_session_locked(sid)

        return len(to_delete)


def create_access_token(
    username: str,
    role: str,
    device_id: str,
    initial_trust_score: float,
    mfa_verified: bool = False,
    metadata: Optional[Dict[str, Any]] = None,
    source_ip: Optional[str] = None,
    initial_status: str = "ACTIVE",
) -> Dict[str, Any]:
    if initial_status not in ("ACTIVE", "STEP_UP_REQUIRED"):
        raise ValueError(f"Unsupported initial session status: {initial_status}")

    cleanup_expired_sessions()

    session_id = f"sess_{secrets.token_hex(16)}"
    jti = secrets.token_hex(16)
    now = time.time()
    expire = now + (ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    idle_timeout = min(expire, now + (SESSION_IDLE_TIMEOUT_MINUTES * 60))
    clamped_trust = max(0.0, min(100.0, float(initial_trust_score)))
    meta_copy = dict(metadata) if metadata else {}
    resolved_source_ip = source_ip or meta_copy.get("source_ip")

    payload = {
        "sub": username,
        "role": role,
        "device_id": device_id,
        "session_id": session_id,
        "jti": jti,
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
        "iat": int(now),
        "exp": int(expire),
        "mfa_verified": bool(mfa_verified),
    }

    encoded_jwt = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

    session_data = {
        "session_id": session_id,
        "username": username,
        "role": role,
        "device_id": device_id,
        "created_at": now,
        "last_activity": now,
        "current_trust_score": clamped_trust,
        "mfa_verified": bool(mfa_verified),
        "metadata": meta_copy,
        "status": initial_status,  # ACTIVE, STEP_UP_REQUIRED, QUARANTINED, REVOKED, EXPIRED
        "active_jti": jti,
        "expires_at": expire,
        "idle_timeout_at": idle_timeout,
        "last_mfa_at": now if mfa_verified else None,
        "mfa_elevation_applied": bool(mfa_verified),
        "used_totp_steps": [],
        "revoked_at": None,
        "revocation_reason": None,
        "source_ip": resolved_source_ip,
    }
    ACTIVE_SESSIONS[session_id] = session_data

    return {
        "access_token": encoded_jwt,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "session_id": session_id,
        "initial_trust_score": initial_trust_score,
    }


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    if not isinstance(token, str) or not token.strip():
        return None
    try:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != JWT_ALGORITHM:
            return None

        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
            issuer=JWT_ISSUER,
            audience=JWT_AUDIENCE,
            options={
                "require": _REQUIRED_JWT_CLAIMS,
                "verify_signature": True,
                "verify_exp": True,
                "verify_iat": True,
                "verify_iss": True,
                "verify_aud": True,
            },
        )
        for key in ("sub", "session_id", "device_id", "jti"):
            if not isinstance(payload.get(key), str) or not payload[key].strip():
                return None
        return payload
    except jwt.PyJWTError:
        return None


def get_session(session_id: str, include_expired: bool = False) -> Optional[Dict[str, Any]]:
    if not isinstance(session_id, str) or not session_id:
        return None
    session = ACTIVE_SESSIONS.get(session_id)
    if not session:
        return None
    if is_session_expired(session):
        _mark_session_expired(session)
        return session if include_expired else None
    return session


def touch_session_activity(session_id: str) -> bool:
    """Refresh last_activity and extend idle timeout for a valid non-quarantined session."""
    session = get_session(session_id)
    if not session:
        return False
    if session.get("status") in _TERMINAL_SESSION_STATUSES or session.get("status") == "QUARANTINED":
        return False
    now = time.time()
    session["last_activity"] = now
    expires_at = session.get("expires_at")
    idle_deadline = now + (SESSION_IDLE_TIMEOUT_MINUTES * 60)
    session["idle_timeout_at"] = min(expires_at, idle_deadline) if expires_at is not None else idle_deadline
    return True


def update_session_trust(session_id: str, new_trust_score: float, status: Optional[str] = None) -> bool:
    with _SESSION_LOCK:
        session = ACTIVE_SESSIONS.get(session_id)
        if not session:
            return False
        if is_session_expired(session):
            _mark_session_expired(session)
            return False

        current_status = session.get("status")
        if current_status in _TERMINAL_SESSION_STATUSES:
            return False

        # Prevent ordinary trust updates from moving a QUARANTINED session back to ACTIVE/STEP_UP_REQUIRED
        if current_status == "QUARANTINED" and status is not None and status != "QUARANTINED":
            return False

        now = time.time()
        session["current_trust_score"] = max(0.0, min(100.0, float(new_trust_score)))
        session["last_activity"] = now
        expires_at = session.get("expires_at")
        idle_deadline = now + (SESSION_IDLE_TIMEOUT_MINUTES * 60)
        session["idle_timeout_at"] = min(expires_at, idle_deadline) if expires_at is not None else idle_deadline

        if status is not None and current_status != "QUARANTINED":
            session["status"] = status
            if status == "REVOKED":
                session["revoked_at"] = session.get("revoked_at") or now
                session["active_jti"] = None
            if status in ("REVOKED", "QUARANTINED", "STEP_UP_REQUIRED"):
                _revoke_ws_tickets_for_session_locked(session_id)
        return True


def revoke_session(session_id: str, reason: str = "ADMIN_REVOCATION") -> bool:
    with _SESSION_LOCK:
        session = ACTIVE_SESSIONS.get(session_id)
        if not session:
            return False
        now = time.time()
        session["status"] = "REVOKED"
        session["revocation_reason"] = reason
        session["revoked_at"] = session.get("revoked_at") or now
        session["active_jti"] = None
        _revoke_ws_tickets_for_session_locked(session_id)
        return True


def rotate_session_token(
    session_id: str,
    *,
    mfa_verified: Optional[bool] = None,
) -> Optional[Dict[str, Any]]:
    """
    Issue a new JWT with a fresh jti for an eligible session, superseding the previous token.
    Returns None if the session is missing, expired, revoked, or quarantined.
    """
    with _SESSION_LOCK:
        session = get_session(session_id)
        if not session:
            return None
        if session.get("status") in _TERMINAL_SESSION_STATUSES or session.get("status") == "QUARANTINED":
            return None

        now = time.time()
        new_jti = secrets.token_hex(16)
        expires_at = session.get("expires_at") or (now + (ACCESS_TOKEN_EXPIRE_MINUTES * 60))
        remaining_seconds = max(1, int(expires_at - now))
        resolved_mfa = session.get("mfa_verified", False) if mfa_verified is None else bool(mfa_verified)

        payload = {
            "sub": session["username"],
            "role": session["role"],
            "device_id": session["device_id"],
            "session_id": session_id,
            "jti": new_jti,
            "iss": JWT_ISSUER,
            "aud": JWT_AUDIENCE,
            "iat": int(now),
            "exp": int(expires_at),
            "mfa_verified": resolved_mfa,
        }
        encoded_jwt = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

        session["active_jti"] = new_jti
        session["mfa_verified"] = resolved_mfa
        session["last_activity"] = now
        idle_deadline = now + (SESSION_IDLE_TIMEOUT_MINUTES * 60)
        session["idle_timeout_at"] = min(expires_at, idle_deadline)
        _revoke_ws_tickets_for_session_locked(session_id)

        return {
            "access_token": encoded_jwt,
            "token_type": "bearer",
            "expires_in": remaining_seconds,
            "session_id": session_id,
        }


def complete_mfa_verification(
    session_id: str,
    *,
    trust_boost: float = 15.0,
) -> Optional[Dict[str, Any]]:
    """
    Atomically activate an eligible session after MFA verification, apply at most one
    trust elevation, record last_mfa_at, and rotate active_jti.
    If token encoding fails, no session fields are mutated.
    """
    with _SESSION_LOCK:
        session = get_session(session_id)
        if not session:
            return None
        if session.get("status") not in ("ACTIVE", "STEP_UP_REQUIRED"):
            return None

        now = time.time()
        already_elevated = bool(session.get("mfa_elevation_applied", False))
        current_trust = float(session.get("current_trust_score", 0.0))
        new_trust = current_trust if already_elevated else max(0.0, min(100.0, current_trust + trust_boost))

        new_jti = secrets.token_hex(16)
        expires_at = session.get("expires_at") or (now + (ACCESS_TOKEN_EXPIRE_MINUTES * 60))
        remaining_seconds = max(1, int(expires_at - now))

        payload = {
            "sub": session["username"],
            "role": session["role"],
            "device_id": session["device_id"],
            "session_id": session_id,
            "jti": new_jti,
            "iss": JWT_ISSUER,
            "aud": JWT_AUDIENCE,
            "iat": int(now),
            "exp": int(expires_at),
            "mfa_verified": True,
        }
        # Encode before mutating any session state so failed signing leaves session unchanged
        encoded_jwt = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)

        session["current_trust_score"] = new_trust
        session["mfa_elevation_applied"] = True
        session["status"] = "ACTIVE"
        session["mfa_verified"] = True
        session["last_mfa_at"] = now
        session["active_jti"] = new_jti
        session["last_activity"] = now
        idle_deadline = now + (SESSION_IDLE_TIMEOUT_MINUTES * 60)
        session["idle_timeout_at"] = min(expires_at, idle_deadline)
        _revoke_ws_tickets_for_session_locked(session_id)

        return {
            "access_token": encoded_jwt,
            "token_type": "bearer",
            "expires_in": remaining_seconds,
            "session_id": session_id,
            "session_status": session["status"],
            "trust_score": new_trust,
            "elevation_applied": not already_elevated,
        }


def sanitize_session_record(session: Dict[str, Any]) -> Dict[str, Any]:
    """Return safe administrative session metadata without internal token/JTI/OTP fields."""
    metadata = session.get("metadata") or {}
    posture = metadata.get("posture") or {}
    return {
        "session_id": session.get("session_id"),
        "username": session.get("username"),
        "role": session.get("role"),
        "device_id": session.get("device_id"),
        "status": session.get("status"),
        "current_trust_score": session.get("current_trust_score"),
        "mfa_verified": bool(session.get("mfa_verified", False)),
        "created_at": session.get("created_at"),
        "last_activity": session.get("last_activity"),
        "expires_at": session.get("expires_at"),
        "idle_timeout_at": session.get("idle_timeout_at"),
        "last_mfa_at": session.get("last_mfa_at"),
        "revoked_at": session.get("revoked_at"),
        "revocation_reason": session.get("revocation_reason"),
        "expired_at": session.get("expired_at"),
        "source_ip": session.get("source_ip"),
        "source_zone": metadata.get("source_zone"),
        "posture_status": posture.get("status"),
    }


def list_sanitized_sessions(include_inactive: bool = True) -> list:
    """Return sanitized session summaries (including expired/revoked history when requested)."""
    return [sanitize_session_record(sess) for sess in list_active_sessions(include_inactive=include_inactive)]


def get_sanitized_telemetry_sessions(include_inactive: bool = False) -> list:
    """
    Shared SOC telemetry and WebSocket helper returning sanitized active session summaries
    without active_jti, raw tokens, secrets, or raw endpoint telemetry blobs.
    """
    return list_sanitized_sessions(include_inactive=include_inactive)


def create_ws_ticket(
    session_id: str,
    *,
    expected_jti: Optional[str] = None,
    expected_device_id: Optional[str] = None,
    ttl_seconds: int = WS_TICKET_TTL_SECONDS,
) -> Optional[Dict[str, Any]]:
    """
    Issue a single-use, short-lived (default 30s) opaque WebSocket authentication ticket
    bound to an active, MFA-verified session and its current JWT active_jti.
    Only the SHA-256 digest of the ticket is stored internally.
    """
    if not isinstance(session_id, str) or not session_id:
        return None
    if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, (int, float)):
        raise ValueError("ttl_seconds must be numeric")
    effective_ttl = max(1.0, min(float(WS_TICKET_TTL_SECONDS), float(ttl_seconds)))

    with _SESSION_LOCK:
        now = time.time()
        _cleanup_expired_ws_tickets_locked(now=now)

        session = get_session(session_id, include_expired=True)
        if not session:
            return None
        if is_session_expired(session, now=now):
            _mark_session_expired(session, now=now)
            return None
        if session.get("status") != "ACTIVE" or not session.get("mfa_verified", False):
            return None

        active_jti = session.get("active_jti")
        device_id = session.get("device_id")
        username = session.get("username")
        if not isinstance(active_jti, str) or not active_jti:
            return None
        if not isinstance(device_id, str) or not device_id or not isinstance(username, str) or not username:
            return None
        if expected_jti is not None and not hmac.compare_digest(active_jti, expected_jti):
            return None
        if expected_device_id is not None and device_id != expected_device_id:
            return None

        session_exp = session.get("expires_at")
        expires_at = now + effective_ttl
        if session_exp is not None:
            expires_at = min(expires_at, float(session_exp))
        if session.get("idle_timeout_at") is not None:
            expires_at = min(expires_at, float(session["idle_timeout_at"]))
        if expires_at <= now:
            return None

        raw_ticket = f"wst_{secrets.token_urlsafe(32)}"
        ticket_hash = _hash_ws_ticket(raw_ticket)
        _WS_TICKETS[ticket_hash] = {
            "username": username,
            "session_id": session_id,
            "jti": active_jti,
            "device_id": device_id,
            "created_at": now,
            "expires_at": expires_at,
        }

        return {
            "ticket": raw_ticket,
            "expires_in": max(1, int(round(expires_at - now))),
            "expires_at": expires_at,
        }


def consume_ws_ticket(
    ticket: str,
    *,
    expected_device_id: Optional[str] = None,
    expected_session_id: Optional[str] = None,
) -> Optional[Dict[str, Any]]:
    """
    Atomically validate and consume a single-use WebSocket authentication ticket.
    Verifies ticket expiration, active session status, session expiry, active_jti match,
    username/device binding, and MFA completion. Returns only the minimal safe context
    needed for WebSocket PDP evaluation, or None on any failure.
    """
    if not isinstance(ticket, str) or not ticket.strip():
        return None

    ticket_hash = _hash_ws_ticket(ticket.strip())
    with _SESSION_LOCK:
        now = time.time()
        record = _WS_TICKETS.pop(ticket_hash, None)
        _cleanup_expired_ws_tickets_locked(now=now)
        if not record:
            return None

        if now >= float(record.get("expires_at", 0.0)):
            return None

        bound_sid = record.get("session_id")
        if expected_session_id is not None and bound_sid != expected_session_id:
            return None
        if expected_device_id is not None and record.get("device_id") != expected_device_id:
            return None

        session = get_session(bound_sid, include_expired=True)
        if not session:
            return None
        if is_session_expired(session, now=now):
            _mark_session_expired(session, now=now)
            return None
        if session.get("status") != "ACTIVE" or not session.get("mfa_verified", False):
            return None

        current_jti = session.get("active_jti")
        bound_jti = record.get("jti")
        if (
            not isinstance(current_jti, str)
            or not isinstance(bound_jti, str)
            or not current_jti
            or not hmac.compare_digest(current_jti, bound_jti)
        ):
            return None

        if (
            session.get("username") != record.get("username")
            or session.get("device_id") != record.get("device_id")
        ):
            return None

        touch_session_activity(bound_sid)
        metadata = session.get("metadata") or {}
        posture = metadata.get("posture") or {}
        posture_compliant = bool(posture.get("is_compliant", False))
        posture_score = float(posture.get("posture_score", 100.0 if posture_compliant else 0.0))
        return {
            "username": session["username"],
            "role": session["role"],
            "device_id": session["device_id"],
            "session_id": session["session_id"],
            "mfa_verified": bool(session.get("mfa_verified", False)),
            "trust_score": float(session.get("current_trust_score", 0.0)),
            "source_ip": session.get("source_ip") or metadata.get("source_ip") or "127.0.0.1",
            "source_zone": metadata.get("source_zone"),
            "country": metadata.get("country", "US"),
            "session_created_at": session.get("created_at"),
            "last_mfa_at": session.get("last_mfa_at"),
            "posture_compliant": posture_compliant,
            "posture_score": posture_score,
            "anomalies": [str(a) for a in (metadata.get("anomalies") or [])],
        }


def list_active_sessions(include_inactive: bool = False) -> list:
    cleanup_expired_sessions()
    if include_inactive:
        return list(ACTIVE_SESSIONS.values())
    return [
        sess
        for sess in ACTIVE_SESSIONS.values()
        if sess.get("status") not in _TERMINAL_SESSION_STATUSES
    ]
