"""
JWT and Session token management for Zero Trust Architecture.
Tokens are bound cryptographically to Device IDs and Session states.
"""
from typing import Dict, Any, Optional
import jwt
import time
import uuid
from ..config import JWT_SECRET_KEY, JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES

# In-memory Active Session Store
ACTIVE_SESSIONS: Dict[str, Dict[str, Any]] = {}

def create_access_token(
    username: str,
    role: str,
    device_id: str,
    initial_trust_score: float,
    mfa_verified: bool = False,
    metadata: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    session_id = f"sess_{uuid.uuid4().hex[:12]}"
    now = time.time()
    expire = now + (ACCESS_TOKEN_EXPIRE_MINUTES * 60)
    
    payload = {
        "sub": username,
        "role": role,
        "device_id": device_id,
        "session_id": session_id,
        "iat": int(now),
        "exp": int(expire),
        "mfa_verified": mfa_verified
    }
    
    encoded_jwt = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    
    session_data = {
        "session_id": session_id,
        "username": username,
        "role": role,
        "device_id": device_id,
        "created_at": now,
        "last_activity": now,
        "current_trust_score": initial_trust_score,
        "mfa_verified": mfa_verified,
        "metadata": metadata or {},
        "status": "ACTIVE"  # ACTIVE, STEP_UP_REQUIRED, QUARANTINED, REVOKED
    }
    ACTIVE_SESSIONS[session_id] = session_data
    
    return {
        "access_token": encoded_jwt,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "session_id": session_id,
        "initial_trust_score": initial_trust_score
    }

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None

def get_session(session_id: str) -> Optional[Dict[str, Any]]:
    return ACTIVE_SESSIONS.get(session_id)

def update_session_trust(session_id: str, new_trust_score: float, status: Optional[str] = None):
    if session_id in ACTIVE_SESSIONS:
        ACTIVE_SESSIONS[session_id]["current_trust_score"] = max(0.0, min(100.0, new_trust_score))
        ACTIVE_SESSIONS[session_id]["last_activity"] = time.time()
        if status:
            ACTIVE_SESSIONS[session_id]["status"] = status

def revoke_session(session_id: str, reason: str = "ADMIN_REVOCATION"):
    if session_id in ACTIVE_SESSIONS:
        ACTIVE_SESSIONS[session_id]["status"] = "REVOKED"
        ACTIVE_SESSIONS[session_id]["revocation_reason"] = reason

def list_active_sessions() -> list:
    return list(ACTIVE_SESSIONS.values())
