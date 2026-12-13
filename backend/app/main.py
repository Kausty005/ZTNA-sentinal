"""
Zero Trust Network Access (ZTNA) Controller & Policy Enforcement Gateway.
Continuous Authentication, Dynamic Authorization, Micro-Segmentation, and SIEM Telemetry Engine.
"""
from contextlib import asynccontextmanager
from typing import Dict, Any, List, Optional
import ipaddress
import os
import re
import time
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Header, Depends, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel
from starlette.requests import HTTPConnection

from . import config
from .config import CORS_ALLOWED_ORIGINS, NETWORK_ZONES, RESOURCE_POLICIES
from .auth.idp import IdentityProvider
from .auth.tokens import (
    complete_mfa_verification, create_access_token, create_ws_ticket, consume_ws_ticket,
    decode_access_token, get_sanitized_telemetry_sessions, get_session,
    is_session_expired, list_sanitized_sessions, rotate_session_token, sanitize_session_record,
    touch_session_activity, update_session_trust, revoke_session, ACTIVE_SESSIONS
)
from .posture.evaluator import (
    MANAGED_DEVICE_INVENTORY,
    PostureEvaluator,
    PostureEvaluationResult,
    DeviceTelemetry,
)
from .trust.trust_engine import TrustEngine, TrustEvaluationContext
from .policy.pdp import (
    PolicyConflictError,
    PolicyDecisionPoint,
    PolicyValidationError,
    ProtectedPolicyError,
)
from .microsegmentation.gateway import MicroSegmentationGateway, ZONE_DEFAULT_IPS
from .microsegmentation.nftables_driver import nft_enforcer
from .microsegmentation.allowlist import allowlist_manager
from .siem.detector import siem_detector
from .workloads import services
from .simulator.scenarios import ScenarioSimulator
from .reports.generator import ReportGenerator

@asynccontextmanager
async def lifespan(_app: FastAPI):
    bootstrap_demo_mfa_secrets()
    yield


app = FastAPI(
    title="Zero Trust Network Access (ZTNA) Enterprise Controller",
    description="Continuous Authentication, Dynamic Authorization, Software-Defined Micro-Segmentation, and SIEM Telemetry",
    version="2.0.0",
    lifespan=lifespan,
)

# Enable CORS only for explicitly configured, non-wildcard origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Device-Id", "X-Source-Zone"],
)

# Global State
AUDIT_LOGS: List[Dict[str, Any]] = []
MAX_AUDIT_LOGS = 200
pdp_engine = PolicyDecisionPoint()

_WS_TICKET_SUBPROTOCOL = "ztna-ticket"
_WS_FORBIDDEN_QUERY_PARAMS = {"token", "jwt", "ticket", "access_token", "authorization", "auth"}


# WebSocket Manager for Real-Time Telemetry Push
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_sessions: Dict[WebSocket, str] = {}

    @staticmethod
    def is_ws_session_valid(session_id: Optional[str]) -> bool:
        """Check session validity without holding locks across async network I/O."""
        if not session_id:
            return False
        session = get_session(session_id)
        if not session:
            return False
        if session.get("status") != "ACTIVE" or not session.get("mfa_verified", False):
            return False
        device_id = session.get("device_id") or ""
        if device_id and siem_detector.is_device_quarantined(device_id):
            return False
        return True

    async def connect(
        self,
        websocket: WebSocket,
        *,
        session_id: str,
        subprotocol: Optional[str] = _WS_TICKET_SUBPROTOCOL,
    ):
        await websocket.accept(subprotocol=subprotocol)
        self.active_connections.append(websocket)
        self.connection_sessions[websocket] = session_id

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        self.connection_sessions.pop(websocket, None)

    async def disconnect_session(self, session_id: str, code: int = 1008):
        targets = [
            conn for conn in list(self.active_connections)
            if self.connection_sessions.get(conn) == session_id
        ]
        for conn in targets:
            self.disconnect(conn)
            try:
                await conn.close(code=code)
            except Exception:
                pass

    async def broadcast(self, message: Dict[str, Any]):
        safe_message = _sanitize_ws_message(message)
        for connection in list(self.active_connections):
            bound_sid = self.connection_sessions.get(connection)
            if connection in self.connection_sessions and not self.is_ws_session_valid(bound_sid):
                self.disconnect(connection)
                try:
                    await connection.close(code=1008)
                except Exception:
                    pass
                continue
            try:
                await connection.send_json(safe_message)
            except Exception:
                self.disconnect(connection)

ws_manager = ConnectionManager()

_AUDIT_LOG_ALLOWED_KEYS = (
    "id",
    "timestamp",
    "time_str",
    "username",
    "role",
    "session_id",
    "policy_id",
    "resource",
    "action",
    "decision",
    "trust_score",
    "device_id",
    "reason",
    "source_ip",
)
_SIEM_ALERT_ALLOWED_KEYS = (
    "id",
    "timestamp",
    "threat_type",
    "severity",
    "source_ip",
    "username",
    "description",
    "remediation",
    "acknowledged",
)
_SUPPORTED_SIMULATOR_SCENARIOS = {
    "legitimate",
    "trust_decay",
    "lateral_attack",
    "posture_degrade",
    "brute_force",
    "impossible_travel",
    "behavioral_anomaly",
    "suspicious_access",
    "coordinated_attack",
    "password_spray",
}
_QUARANTINE_DEVICE_RE = re.compile(r"^[A-Za-z0-9._:-]{2,64}$")
_SENSITIVE_TEXT_SCRUB_RE = re.compile(
    r"(Bearer\s+[A-Za-z0-9._-]+|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+|wst_[A-Za-z0-9_-]+|\$argon2(?:id|i|d)\$[^\s,;]+)"
)
_AUTH_ENUM_MARKERS = ("unknown username", "invalid password", "attempt ", "account locked")


def _mask_session_id(session_id: Any) -> Optional[str]:
    if not isinstance(session_id, str) or not session_id:
        return None
    if len(session_id) <= 14:
        return "***"
    return f"{session_id[:9]}...{session_id[-4:]}"


def _sanitize_text(value: Any) -> str:
    if value is None:
        return ""
    return _SENSITIVE_TEXT_SCRUB_RE.sub("[REDACTED]", str(value))


def _sanitize_audit_log_entry(entry: Dict[str, Any]) -> Dict[str, Any]:
    """Project an audit entry cleanly, masking session IDs and redacting internal login failure reasons."""
    sanitized: Dict[str, Any] = {key: entry.get(key) for key in _AUDIT_LOG_ALLOWED_KEYS if key in entry}
    sanitized["session_id"] = _mask_session_id(entry.get("session_id"))

    raw_reason = str(entry.get("reason", ""))
    lowered = raw_reason.lower()
    is_login_failure = entry.get("resource") == "/api/auth/login" and entry.get("decision") == "DENY"
    if is_login_failure or any(marker in lowered for marker in _AUTH_ENUM_MARKERS):
        sanitized["reason"] = "Authentication failed"
    else:
        sanitized["reason"] = _sanitize_text(raw_reason)
    return sanitized


def _sanitize_siem_alert(alert: Dict[str, Any]) -> Dict[str, Any]:
    sanitized: Dict[str, Any] = {key: alert.get(key) for key in _SIEM_ALERT_ALLOWED_KEYS if key in alert}
    if "description" in sanitized:
        sanitized["description"] = _sanitize_text(sanitized["description"])
    if "remediation" in sanitized:
        sanitized["remediation"] = _sanitize_text(sanitized["remediation"])
    return sanitized


def _sanitize_ws_sessions_payload(sessions: Any) -> Any:
    if not isinstance(sessions, list):
        return sessions
    sanitized_list = []
    for item in sessions:
        if isinstance(item, dict):
            # Defense-in-depth: normalize raw session dicts or scrub already-sanitized ones
            if any(k in item for k in ("active_jti", "used_totp_steps", "metadata", "password_hash", "mfa_secret")):
                sanitized_list.append(sanitize_session_record(item))
            else:
                sanitized_list.append(item)
    return sanitized_list


def _sanitize_ws_message(message: Dict[str, Any]) -> Dict[str, Any]:
    msg_type = message.get("type")
    payload = message.get("payload")
    if msg_type == "AUDIT_EVENT" and isinstance(payload, dict):
        return {**message, "payload": _sanitize_audit_log_entry(payload)}
    if msg_type == "THREAT_ALERT" and isinstance(payload, dict):
        return {**message, "payload": _sanitize_siem_alert(payload)}
    if msg_type == "SESSIONS_UPDATED" and isinstance(payload, list):
        return {**message, "payload": _sanitize_ws_sessions_payload(payload)}
    if msg_type == "INITIAL_SNAPSHOT" and isinstance(payload, dict):
        sanitized_payload = dict(payload)
        if isinstance(payload.get("recent_logs"), list):
            sanitized_payload["recent_logs"] = [_sanitize_audit_log_entry(e) for e in payload["recent_logs"] if isinstance(e, dict)]
        if isinstance(payload.get("recent_alerts"), list):
            sanitized_payload["recent_alerts"] = [_sanitize_siem_alert(a) for a in payload["recent_alerts"] if isinstance(a, dict)]
        if isinstance(payload.get("active_sessions"), list):
            sanitized_payload["active_sessions"] = _sanitize_ws_sessions_payload(payload["active_sessions"])
        return {**message, "payload": sanitized_payload}
    return message


def _is_simulator_enabled() -> bool:
    """Resolve runtime simulator enablement with fail-closed behavior in production or on invalid config."""
    active_env = os.getenv("ZTNA_ENV", config.ZTNA_ENV).strip().lower()
    if active_env in {"production", "prod"}:
        return False
    if "ZTNA_ENABLE_SIMULATOR" in os.environ:
        try:
            return config.resolve_simulator_enabled()
        except ValueError:
            return False
    return bool(config.ZTNA_ENABLE_SIMULATOR)


def _is_demo_mfa_bootstrap_enabled() -> bool:
    """Resolve dev/demo/test-only demo TOTP bootstrapping with strict fail-closed defaults."""
    active_env = os.getenv("ZTNA_ENV", config.ZTNA_ENV).strip().lower()
    if active_env in {"production", "prod"}:
        return False
    if "ZTNA_BOOTSTRAP_DEMO_MFA" in os.environ:
        try:
            return config.resolve_demo_mfa_bootstrap_enabled()
        except ValueError:
            return False
    return bool(config.ZTNA_BOOTSTRAP_DEMO_MFA)


def bootstrap_demo_mfa_secrets() -> Dict[str, Any]:
    """
    Opt-in, dev/demo/test-only bootstrapping of genuine RFC 6238 TOTP secrets for built-in
    MFA demo users (`alice_admin`, `bob_finance`). Provisioning URIs print ONLY to local stdout.
    """
    if not _is_demo_mfa_bootstrap_enabled():
        return {}

    env_overrides = {
        "alice_admin": os.getenv("ZTNA_DEMO_ADMIN_TOTP_SECRET", "").strip() or None,
        "bob_finance": os.getenv("ZTNA_DEMO_FINANCE_TOTP_SECRET", "").strip() or None,
    }
    bootstrapped: Dict[str, Any] = {}
    for uname, override in env_overrides.items():
        res = IdentityProvider.enroll_mfa(uname, secret_override=override)
        if res.get("enrolled"):
            bootstrapped[uname] = res
            print(
                f"[ZTNA-DEMO-MFA] user={uname} secret={res['secret']} uri={res['provisioning_uri']}",
                flush=True,
            )
    return bootstrapped


def _get_trusted_proxy_networks() -> List[Any]:
    if "ZTNA_TRUSTED_PROXY_IPS" in os.environ:
        try:
            return config.resolve_trusted_proxy_networks()
        except ValueError:
            return []
    return list(config.ZTNA_TRUSTED_PROXY_NETWORKS)


def _is_ip_in_networks(ip_str: Optional[str], networks: List[Any]) -> bool:
    if not ip_str or not networks:
        return False
    try:
        addr = ipaddress.ip_address(ip_str.strip())
    except ValueError:
        return False
    return any(addr in net for net in networks)


def _extract_forwarded_client_ip(request: Optional[HTTPConnection], trusted_networks: List[Any]) -> Optional[str]:
    if not request or not trusted_networks:
        return None
    raw_xff = request.headers.get("x-forwarded-for", "")
    if not raw_xff.strip():
        return None
    hops = [part.strip() for part in raw_xff.split(",") if part.strip()]
    for hop in reversed(hops):
        try:
            addr = ipaddress.ip_address(hop)
        except ValueError:
            continue
        if not any(addr in net for net in trusted_networks):
            return str(addr)
    return None


def _validate_quarantine_entity(entity: str) -> str:
    if not isinstance(entity, str):
        raise HTTPException(status_code=400, detail="Invalid quarantine entity identifier")
    cleaned = entity.strip()
    if not cleaned or any(ord(ch) < 32 for ch in cleaned):
        raise HTTPException(status_code=400, detail="Invalid quarantine entity identifier")
    try:
        return str(ipaddress.ip_address(cleaned))
    except ValueError:
        pass
    if not _QUARANTINE_DEVICE_RE.fullmatch(cleaned):
        raise HTTPException(status_code=400, detail="Invalid quarantine entity identifier")
    return cleaned

def log_audit_event(
    username: str,
    role: str,
    resource: str,
    decision: str,
    trust_score: float,
    device_id: str,
    reason: str,
    source_ip: str = "127.0.0.1",
    action: str = "GET",
    session_id: Optional[str] = None,
    policy_id: Optional[str] = None,
):
    event = {
        "id": f"evt_{int(time.time()*1000) % 1000000}",
        "timestamp": time.time(),
        "time_str": time.strftime("%H:%M:%S", time.localtime()),
        "username": username,
        "role": role,
        "session_id": session_id,
        "policy_id": policy_id,
        "resource": resource,
        "action": action,
        "decision": decision,
        "trust_score": trust_score,
        "device_id": device_id,
        "reason": reason,
        "source_ip": source_ip
    }
    AUDIT_LOGS.insert(0, event)
    if len(AUDIT_LOGS) > MAX_AUDIT_LOGS:
        AUDIT_LOGS.pop()
    return event

# Hook simulation events to websocket broadcast
def on_simulation_event(event_type: str, data: Any):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.create_task(ws_manager.broadcast({
                "type": event_type,
                "payload": data,
                "timestamp": time.time()
            }))
    except Exception:
        pass

simulator = ScenarioSimulator(pdp=pdp_engine, emit_callback=on_simulation_event, audit_logger=log_audit_event)

# ----------------- Models ----------------- #
class LoginRequest(BaseModel):
    username: str
    password: str
    device_telemetry: Optional[DeviceTelemetry] = None
    source_ip: str = "10.0.2.45"
    country: str = "United States"
    source_zone: Optional[str] = None

class MfaVerifyRequest(BaseModel):
    username: Optional[str] = None
    mfa_code: str
    session_id: Optional[str] = None

class MfaEnrollConfirmRequest(BaseModel):
    mfa_code: str

class PolicyEvaluationRequest(BaseModel):
    resource: str
    action: str = "GET"
    source_ip: Optional[str] = None
    source_zone: Optional[str] = None
    device_telemetry: Optional[DeviceTelemetry] = None


class AllowlistRuleRequest(BaseModel):
    id: Optional[str] = None
    name: str
    source_zone: str
    dest_zone: str
    protocol: str = "TCP"
    ports: List[int] = [443]
    requires_ztna_token: bool = True
    min_trust: float = 80.0
    allowed_roles: List[str] = ["ADMIN"]
    enabled: bool = True
    description: str = ""


def _resolve_trusted_client_ip(request: Optional[HTTPConnection], claimed_ip: Optional[str]) -> str:
    """
    Resolve client IP safely:
    - Loopback / TestClient preserves validated claimed_ip fallback for local proxying and tests.
    - Socket peers explicitly listed in ZTNA_TRUSTED_PROXY_IPS inspect X-Forwarded-For right-to-left
      (and fall back to validated claimed_ip only in dev/demo/test envs when XFF is absent).
    - All other peers ignore spoofed X-Forwarded-For / X-Real-IP / claimed_ip completely.
    """
    peer_host = request.client.host if (request and request.client) else None
    if peer_host in ("testclient", "127.0.0.1", "::1") or peer_host is None:
        if isinstance(claimed_ip, str) and claimed_ip.strip():
            try:
                return str(ipaddress.ip_address(claimed_ip.strip()))
            except ValueError:
                pass
        return "0.0.0.0"

    trusted_networks = _get_trusted_proxy_networks()
    if _is_ip_in_networks(peer_host, trusted_networks):
        forwarded_ip = _extract_forwarded_client_ip(request, trusted_networks)
        if forwarded_ip:
            return forwarded_ip
        active_env = os.getenv("ZTNA_ENV", config.ZTNA_ENV).strip().lower()
        if active_env in {"development", "dev", "demo", "test", "testing"} and isinstance(claimed_ip, str) and claimed_ip.strip():
            try:
                return str(ipaddress.ip_address(claimed_ip.strip()))
            except ValueError:
                pass
        return peer_host

    return peer_host


def _derive_source_zone_from_ip(ip_str: str) -> str:
    """
    Derive the authoritative network zone server-side from IP/subnet topology.
    External or unmapped addresses default to the untrusted DMZ_PUBLIC zone.
    """
    try:
        ip_obj = ipaddress.ip_address(ip_str)
    except ValueError:
        return "DMZ_PUBLIC"

    for zone_id, zone_info in NETWORK_ZONES.items():
        subnet = zone_info.get("subnet")
        if subnet and ip_obj in ipaddress.ip_network(subnet, strict=False):
            return zone_id

    if ip_obj.is_loopback or ip_obj in ipaddress.ip_network("10.0.0.0/8"):
        return "USER_CORPORATE"

    return "DMZ_PUBLIC"

async def _authenticate_ztna_session(
    authorization: Optional[str],
    x_device_id: Optional[str],
    *,
    allow_step_up: bool = False,
) -> Dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed ZTNA Bearer authorization token")

    token = authorization[len("Bearer "):].strip()
    if not token:
        raise HTTPException(status_code=401, detail="Missing or malformed ZTNA Bearer authorization token")

    claims = decode_access_token(token)
    if not claims:
        raise HTTPException(status_code=401, detail="Invalid, expired, or tampered ZTNA token")

    session = get_session(claims.get("session_id", ""), include_expired=True)
    if not session:
        raise HTTPException(status_code=401, detail="ZTNA session has been revoked or terminated")

    status = session.get("status")
    if status == "REVOKED":
        raise HTTPException(status_code=401, detail="ZTNA session has been revoked or terminated")
    if status == "EXPIRED" or is_session_expired(session):
        raise HTTPException(status_code=401, detail="ZTNA session has expired")
    if status == "QUARANTINED":
        raise HTTPException(status_code=403, detail="ZTNA session quarantined due to active security threat")

    if not session.get("active_jti") or claims.get("jti") != session.get("active_jti"):
        raise HTTPException(status_code=401, detail="ZTNA token has been superseded or revoked")

    if claims.get("sub") != session.get("username") or claims.get("device_id") != session.get("device_id"):
        raise HTTPException(status_code=401, detail="ZTNA token binding mismatch")

    if x_device_id is not None and x_device_id != session.get("device_id"):
        raise HTTPException(status_code=403, detail="Device identifier mismatch for authenticated session")

    if status == "STEP_UP_REQUIRED" and not allow_step_up:
        raise HTTPException(
            status_code=403,
            detail="Step-Up MFA verification required before accessing protected resources",
        )
    if status not in ("ACTIVE", "STEP_UP_REQUIRED"):
        raise HTTPException(status_code=401, detail="ZTNA session is not active")

    touch_session_activity(session["session_id"])

    return {
        "username": session["username"],
        "role": session["role"],
        "device_id": session["device_id"],
        "session": session,
        "mfa_verified": session.get("mfa_verified", False),
    }

# Helper dependency to extract and continuously verify bearer tokens for protected workloads
async def get_current_ztna_context(
    authorization: Optional[str] = Header(None),
    x_device_id: Optional[str] = Header(None),
) -> Dict[str, Any]:
    return await _authenticate_ztna_session(authorization, x_device_id, allow_step_up=False)

# Narrow dependency allowing STEP_UP_REQUIRED sessions solely for MFA/logout lifecycle actions
async def get_current_auth_lifecycle_context(
    authorization: Optional[str] = Header(None),
    x_device_id: Optional[str] = Header(None),
) -> Dict[str, Any]:
    return await _authenticate_ztna_session(authorization, x_device_id, allow_step_up=True)

# Administrative dependency that audits rejected unauthenticated/step-up/quarantined admin requests
async def get_admin_ztna_context(
    request: Request,
    authorization: Optional[str] = Header(None),
    x_device_id: Optional[str] = Header(None),
) -> Dict[str, Any]:
    try:
        return await _authenticate_ztna_session(authorization, x_device_id, allow_step_up=False)
    except HTTPException as exc:
        audit_user = "ANONYMOUS"
        audit_role = "UNKNOWN"
        audit_sid = None
        audit_dev = "UNKNOWN"
        if authorization and authorization.startswith("Bearer "):
            claims = decode_access_token(authorization[len("Bearer "):].strip())
            if claims:
                audit_user = claims.get("sub", "ANONYMOUS")
                audit_role = claims.get("role", "UNKNOWN")
                audit_sid = claims.get("session_id")
                audit_dev = claims.get("device_id", "UNKNOWN")
        evt = log_audit_event(
            username=audit_user,
            role=audit_role,
            resource=request.url.path,
            decision="DENY",
            trust_score=0.0,
            device_id=audit_dev,
            reason=f"Administrative access rejected ({exc.status_code}): {exc.detail}",
            source_ip=_resolve_trusted_client_ip(request, None),
            action=request.method,
            session_id=audit_sid,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise

def _extract_ws_ticket_from_subprotocols(websocket: WebSocket) -> Optional[str]:
    """
    Extract a single-use WebSocket ticket offered via subprotocol list:
    ['ztna-ticket', '<ticket>']. Rejects URL query credentials and malformed offers.
    """
    if any(param.lower() in _WS_FORBIDDEN_QUERY_PARAMS for param in websocket.query_params.keys()):
        return None

    offered = list(websocket.scope.get("subprotocols") or [])
    if len(offered) != 2:
        return None

    marker, candidate = offered[0], offered[1]
    if marker != _WS_TICKET_SUBPROTOCOL:
        return None
    if not isinstance(candidate, str) or not candidate or candidate != candidate.strip():
        return None
    if candidate == _WS_TICKET_SUBPROTOCOL or candidate.startswith("eyJ"):
        return None
    if any(ch.isspace() or ch == "," or ord(ch) < 32 for ch in candidate):
        return None
    return candidate


# ----------------- WebSocket ----------------- #
@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    peer_ip = _resolve_trusted_client_ip(websocket, None)
    x_device_id = websocket.headers.get("x-device-id")
    x_source_zone = websocket.headers.get("x-source-zone")

    ticket = _extract_ws_ticket_from_subprotocols(websocket)
    if not ticket:
        evt = log_audit_event(
            username="ANONYMOUS",
            role="UNKNOWN",
            resource="/ws/telemetry",
            decision="DENY",
            trust_score=0.0,
            device_id=x_device_id or "UNKNOWN",
            reason="WebSocket rejected: missing or malformed subprotocol ticket",
            source_ip=peer_ip,
            action="GET",
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        await websocket.close(code=1008)
        return

    ticket_ctx = consume_ws_ticket(ticket, expected_device_id=x_device_id)
    if not ticket_ctx:
        evt = log_audit_event(
            username="ANONYMOUS",
            role="UNKNOWN",
            resource="/ws/telemetry",
            decision="DENY",
            trust_score=0.0,
            device_id=x_device_id or "UNKNOWN",
            reason="WebSocket rejected: invalid, expired, or reused ticket",
            source_ip=peer_ip,
            action="GET",
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        await websocket.close(code=1008)
        return

    session_ip = ticket_ctx.get("source_ip") or "0.0.0.0"
    resolved_ip = (
        peer_ip
        if (websocket.client and websocket.client.host not in ("testclient", "127.0.0.1", "::1"))
        else session_ip
    )
    trusted_zone = ticket_ctx.get("source_zone") or _derive_source_zone_from_ip(resolved_ip)
    posture_compliant = bool(ticket_ctx.get("posture_compliant", False))
    posture_result = PostureEvaluationResult(
        device_id=ticket_ctx["device_id"],
        posture_score=float(ticket_ctx.get("posture_score", 100.0 if posture_compliant else 0.0)),
        is_compliant=posture_compliant,
        status="COMPLIANT" if posture_compliant else "NON_COMPLIANT",
        findings=[] if posture_compliant else ["Session posture is not compliant"],
        breakdown={},
    )
    session_created_at = ticket_ctx.get("session_created_at")
    eval_res = await _evaluate_abac_and_trust(
        username=ticket_ctx["username"],
        role=ticket_ctx["role"],
        device_id=ticket_ctx["device_id"],
        session_id=ticket_ctx["session_id"],
        mfa_verified=bool(ticket_ctx.get("mfa_verified", False)),
        resolved_ip=resolved_ip,
        trusted_zone=trusted_zone,
        country=ticket_ctx.get("country", "US"),
        session_created_at=float(session_created_at) if session_created_at is not None else time.time(),
        last_mfa_at=ticket_ctx.get("last_mfa_at"),
        current_trust_score=float(ticket_ctx.get("trust_score", 0.0)),
        posture_result=posture_result,
        anomalies=list(ticket_ctx.get("anomalies") or []),
        resource_path="/ws/telemetry",
        action="GET",
        claimed_source_zone=x_source_zone,
        audit_allow=True,
    )

    if eval_res["decision"] != "ALLOW" or not ws_manager.is_ws_session_valid(ticket_ctx["session_id"]):
        await websocket.close(code=1008)
        return

    bound_sid = ticket_ctx["session_id"]
    await ws_manager.connect(websocket, session_id=bound_sid, subprotocol=_WS_TICKET_SUBPROTOCOL)
    try:
        if not ws_manager.is_ws_session_valid(bound_sid):
            await ws_manager.disconnect_session(bound_sid, code=1008)
            return

        snapshot = _sanitize_ws_message({
            "type": "INITIAL_SNAPSHOT",
            "payload": {
                "stats": get_telemetry_metrics(),
                "recent_logs": AUDIT_LOGS[:20],
                "active_sessions": get_sanitized_telemetry_sessions(include_inactive=False),
                "recent_alerts": siem_detector.get_alerts(15),
                "traffic_flows": MicroSegmentationGateway.get_traffic_flows(20),
            },
        })
        await websocket.send_json(snapshot)
        while True:
            # Keep socket alive and enforce continuous session validity before responding
            data = await websocket.receive_text()
            if not ws_manager.is_ws_session_valid(bound_sid):
                await ws_manager.disconnect_session(bound_sid, code=1008)
                break
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)

# ----------------- Authentication Endpoints ----------------- #
@app.post("/api/auth/login")
async def login(req: LoginRequest, request: Request):
    trusted_ip = _resolve_trusted_client_ip(request, req.source_ip)
    trusted_source_zone = _derive_source_zone_from_ip(trusted_ip)

    # Check if IP is in quarantine
    if siem_detector.is_ip_quarantined(trusted_ip):
        raise HTTPException(
            status_code=403,
            detail="Client IP is currently under automated quarantine due to suspicious brute force activity"
        )
        
    auth_result = IdentityProvider.authenticate(req.username, req.password)
    req_device_id = req.device_telemetry.device_id if req.device_telemetry else None

    # Check threat detector for brute force / spraying tracking
    alert = siem_detector.record_login_attempt(
        trusted_ip,
        req.username,
        auth_result["authenticated"],
        country=req.country,
        device_id=req_device_id,
    )
    if alert:
        if siem_detector.is_ip_quarantined(trusted_ip):
            nft_enforcer.quarantine_ip(trusted_ip, reason=alert["threat_type"])
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": alert})

    if not auth_result["authenticated"]:
        # Log failed access event using internal detail while returning generic error externally
        evt = log_audit_event(
            username=req.username,
            role="UNKNOWN",
            resource="/api/auth/login",
            decision="DENY",
            trust_score=0.0,
            device_id=req_device_id or "UNKNOWN",
            reason=auth_result.get("internal_reason", auth_result["error"]),
            source_ip=trusted_ip
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=401, detail=auth_result["error"])

    # Device Posture Evaluation
    telemetry = req.device_telemetry or DeviceTelemetry(device_id=auth_result["assigned_device_id"])
    posture_result = PostureEvaluator.evaluate(telemetry)

    # Impossible Travel Check
    travel_alert = siem_detector.check_impossible_travel(
        req.username, req.country, trusted_ip, device_id=telemetry.device_id
    )
    if travel_alert:
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": travel_alert})

    # Behavioral Anomaly Analysis
    beh_analysis = siem_detector.analyze_behavior(
        username=req.username,
        role=auth_result["role"],
        device_id=telemetry.device_id,
        source_ip=trusted_ip,
        country=req.country,
        resource="/api/auth/login",
        update_baseline=not bool(travel_alert),
    )
    for b_alert in beh_analysis["alerts"]:
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": b_alert})

    mfa_required = bool(auth_result["mfa_required"])
    initial_status = "STEP_UP_REQUIRED" if mfa_required else "ACTIVE"

    is_registered_device = (
        telemetry.device_id in MANAGED_DEVICE_INVENTORY
        and MANAGED_DEVICE_INVENTORY[telemetry.device_id].get("registered", False)
    )
    login_anomalies: List[str] = list(beh_analysis["anomalies_detected"])
    if travel_alert and "IMPOSSIBLE_TRAVEL" not in login_anomalies:
        login_anomalies.append("IMPOSSIBLE_TRAVEL")
    if siem_detector.is_device_quarantined(telemetry.device_id):
        login_anomalies.append("DEVICE_QUARANTINED")
    # Reserve POSTURE_TAMPER for actual integrity/identity inconsistencies (not ordinary AV/firewall/encryption failures)
    if (
        telemetry.jailbroken_or_rooted
        or telemetry.device_id != auth_result["assigned_device_id"]
        or (is_registered_device and not telemetry.client_cert_valid)
    ):
        login_anomalies.append("POSTURE_TAMPER")

    # Trust Score Computation (MFA has not been verified yet at initial password login)
    ctx = TrustEvaluationContext(
        username=req.username,
        role=auth_result["role"],
        mfa_verified=False,
        posture_result=posture_result,
        source_ip=trusted_ip,
        source_country=req.country,
        anomalies_detected=login_anomalies
    )
    trust = TrustEngine.calculate_trust_score(ctx)

    session_metadata = {
        "posture": posture_result.model_dump(),
        "device_telemetry": telemetry.model_dump(),
        "country": req.country,
        "source_ip": trusted_ip,
        "source_zone": trusted_source_zone,
        "anomalies": login_anomalies,
    }

    # Issue Session Token
    token_resp = create_access_token(
        username=req.username,
        role=auth_result["role"],
        device_id=telemetry.device_id,
        initial_trust_score=trust["trust_score"],
        mfa_verified=False,
        metadata=session_metadata,
        source_ip=trusted_ip,
        initial_status=initial_status,
    )

    evt = log_audit_event(
        username=req.username,
        role=auth_result["role"],
        resource="/api/auth/login",
        decision="STEP_UP_MFA" if mfa_required else "ALLOW",
        trust_score=trust["trust_score"],
        device_id=telemetry.device_id,
        reason=(
            f"Authentication successful; Step-Up MFA required. Posture={posture_result.status}, Trust={trust['trust_score']}"
            if mfa_required
            else f"Authentication successful. Posture={posture_result.status}, Trust={trust['trust_score']}"
        ),
        source_ip=trusted_ip,
        action="POST",
        session_id=token_resp["session_id"],
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": get_sanitized_telemetry_sessions()})

    return {
        "status": "success",
        "mfa_required": mfa_required,
        "session_status": initial_status,
        "auth": auth_result,
        "token": token_resp,
        "posture": posture_result,
        "trust": trust
    }

@app.post("/api/auth/mfa/verify")
async def verify_mfa(
    req: MfaVerifyRequest,
    context: Dict[str, Any] = Depends(get_current_auth_lifecycle_context),
):
    session = context["session"]
    auth_username = context["username"]

    if req.username is not None and req.username != auth_username:
        raise HTTPException(status_code=403, detail="Authenticated user does not match MFA verification request")
    if req.session_id is not None and req.session_id != session["session_id"]:
        raise HTTPException(status_code=403, detail="Authenticated session does not match MFA verification request")

    if is_session_expired(session) or session.get("status") not in ("ACTIVE", "STEP_UP_REQUIRED"):
        raise HTTPException(status_code=403, detail="ZTNA session is not eligible for MFA verification")

    valid = IdentityProvider.verify_mfa(auth_username, req.mfa_code)
    if not valid:
        evt = log_audit_event(
            username=auth_username,
            role=session["role"],
            resource="/api/auth/mfa/verify",
            decision="DENY",
            trust_score=session["current_trust_score"],
            device_id=session["device_id"],
            reason="Invalid MFA verification code provided",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="POST",
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=401, detail="Invalid MFA verification code")

    # Atomically apply one-time trust elevation, activate session, record last_mfa_at, and rotate active_jti
    try:
        completed = complete_mfa_verification(session["session_id"], trust_boost=15.0)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to complete MFA token rotation") from exc

    if not completed:
        raise HTTPException(status_code=403, detail="ZTNA session is no longer eligible for MFA activation")

    new_trust = completed["trust_score"]

    evt = log_audit_event(
        username=auth_username,
        role=session["role"],
        resource="/api/auth/mfa/verify",
        decision="ALLOW",
        trust_score=new_trust,
        device_id=session["device_id"],
        reason="MFA challenge verified successfully. Session activated.",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": get_sanitized_telemetry_sessions()})

    return {
        "status": "success",
        "message": "MFA verified. Step-Up authentication complete.",
        "session_id": completed["session_id"],
        "session_status": completed["session_status"],
        "elevated_trust_score": new_trust,
        "trust_score": new_trust,
        "mfa_elevation_applied": completed["elevation_applied"],
        "access_token": completed["access_token"],
        "token_type": completed["token_type"],
        "expires_in": completed["expires_in"],
    }

@app.post("/api/auth/mfa/enroll")
async def enroll_mfa(
    context: Dict[str, Any] = Depends(get_current_ztna_context),
):
    auth_username = context["username"]
    session_id = context["session"]["session_id"]
    res = IdentityProvider.begin_mfa_enrollment(auth_username, session_id=session_id)
    if not res.get("pending"):
        reason = res.get("reason")
        status_code = 409 if reason in ("ALREADY_ENROLLED", "ENROLLMENT_IN_PROGRESS") else 400
        raise HTTPException(status_code=status_code, detail=res.get("error", "MFA enrollment failed"))

    return JSONResponse(
        content={
            "status": "pending_confirmation",
            "username": auth_username,
            "issuer": res["issuer"],
            "provisioning_uri": res["provisioning_uri"],
            "secret": res["secret"],
            "expires_in": res["expires_in"],
            "migrated_placeholder": res["migrated_placeholder"],
            "message": "Scan the provisioning URI and confirm with a valid TOTP code before activation.",
        },
        headers={"Cache-Control": "no-store", "Pragma": "no-cache"},
    )

@app.post("/api/auth/mfa/enroll/confirm")
async def confirm_mfa_enrollment(
    req: MfaEnrollConfirmRequest,
    context: Dict[str, Any] = Depends(get_current_ztna_context),
):
    session = context["session"]
    auth_username = context["username"]
    res = IdentityProvider.confirm_mfa_enrollment(
        auth_username,
        req.mfa_code,
        session_id=session["session_id"],
    )

    if not res.get("confirmed"):
        reason = res.get("reason")
        if reason == "ALREADY_ENROLLED":
            raise HTTPException(status_code=409, detail=res.get("error", "MFA already enrolled"))
        if reason == "SESSION_MISMATCH":
            raise HTTPException(status_code=403, detail=res.get("error", "MFA enrollment session mismatch"))
        if reason in ("NO_PENDING_ENROLLMENT", "PENDING_ENROLLMENT_EXPIRED"):
            raise HTTPException(status_code=400, detail=res.get("error", "No valid pending MFA enrollment"))
        evt = log_audit_event(
            username=auth_username,
            role=session["role"],
            resource="/api/auth/mfa/enroll/confirm",
            decision="DENY",
            trust_score=session["current_trust_score"],
            device_id=session["device_id"],
            reason="Invalid MFA enrollment confirmation code",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="POST",
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=401, detail=res.get("error", "Invalid MFA confirmation code"))

    evt = log_audit_event(
        username=auth_username,
        role=session["role"],
        resource="/api/auth/mfa/enroll/confirm",
        decision="ALLOW",
        trust_score=session["current_trust_score"],
        device_id=session["device_id"],
        reason="MFA TOTP enrollment confirmed and activated.",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})

    return JSONResponse(
        content={
            "status": "success",
            "username": auth_username,
            "mfa_enabled": True,
            "message": "MFA enrollment confirmed and activated.",
        },
        headers={"Cache-Control": "no-store", "Pragma": "no-cache"},
    )

@app.post("/api/auth/logout")
async def logout(
    context: Dict[str, Any] = Depends(get_current_auth_lifecycle_context),
):
    session = context["session"]
    session_id = session["session_id"]
    revoke_session(session_id, reason="USER_LOGOUT")
    await ws_manager.disconnect_session(session_id, code=1008)

    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource="/api/auth/logout",
        decision="ALLOW",
        trust_score=session["current_trust_score"],
        device_id=context["device_id"],
        reason="User logged out; ZTNA session revoked.",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": get_sanitized_telemetry_sessions()})
    await ws_manager.broadcast({"type": "STATS_UPDATED", "payload": get_telemetry_metrics()})

    return {
        "status": "success",
        "message": "Logged out and ZTNA session revoked",
        "session_id": session_id,
        "session_status": "REVOKED",
    }

@app.get("/api/auth/me")
async def get_my_profile(
    request: Request,
    context: Dict[str, Any] = Depends(get_current_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/auth/me",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    profile = IdentityProvider.get_public_profile(context["username"])
    if not profile:
        raise HTTPException(status_code=404, detail="Authenticated user profile not found")
    return profile

@app.get("/api/auth/users")
async def get_users(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/auth/users",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return IdentityProvider.list_users()

@app.get("/api/auth/sessions")
async def get_sessions(
    request: Request,
    include_inactive: bool = Query(True),
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/auth/sessions",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return list_sanitized_sessions(include_inactive=include_inactive)


@app.post("/api/auth/ws-ticket")
async def issue_ws_ticket(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/auth/ws-ticket",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    session = context["session"]
    issued = create_ws_ticket(
        session["session_id"],
        expected_jti=session.get("active_jti"),
        expected_device_id=context["device_id"],
    )
    if not issued:
        raise HTTPException(
            status_code=403,
            detail="Unable to issue WebSocket ticket for current session state",
        )
    return JSONResponse(
        content={
            "ticket": issued["ticket"],
            "expires_in": issued["expires_in"],
            "expires_at": issued["expires_at"],
            "token_type": "ws-ticket",
        },
        headers={"Cache-Control": "no-store", "Pragma": "no-cache"},
    )

# ----------------- Access Evaluation & Unified PEP Enforcement ----------------- #
def _fail_closed_posture(device_id: str, reason: str) -> PostureEvaluationResult:
    return PostureEvaluationResult(
        device_id=device_id,
        posture_score=0.0,
        is_compliant=False,
        status="NON_COMPLIANT",
        findings=[reason],
        breakdown={
            "os_hygiene": 0.0,
            "encryption": 0.0,
            "edr_firewall": 0.0,
            "mdm_inventory": 0.0,
            "patch_status": 0.0,
        },
    )


def _resolve_session_posture(
    session: Dict[str, Any],
    device_id: str,
    supplied_telemetry: Optional[DeviceTelemetry],
) -> tuple[PostureEvaluationResult, List[str]]:
    """
    Resolve current device posture from trusted session-bound state without trusting
    missing telemetry as compliant or allowing self-reported compliance spoofing.
    Reserves POSTURE_TAMPER for actual integrity or identity inconsistencies.
    """
    metadata = session.setdefault("metadata", {})
    session_anomalies = metadata.setdefault("anomalies", [])
    anomalies = list(session_anomalies)
    prior_posture_dict = metadata.get("posture")
    prior_telemetry_dict = metadata.get("device_telemetry")

    def _add_tamper() -> None:
        if "POSTURE_TAMPER" not in session_anomalies:
            session_anomalies.append("POSTURE_TAMPER")
        if "POSTURE_TAMPER" not in anomalies:
            anomalies.append("POSTURE_TAMPER")

    is_registered_device = (
        device_id in MANAGED_DEVICE_INVENTORY
        and MANAGED_DEVICE_INVENTORY[device_id].get("registered", False)
    )

    if supplied_telemetry is not None:
        # 1. Reject device_id mismatch without overwriting trusted session posture
        if supplied_telemetry.device_id != device_id:
            _add_tamper()
            if isinstance(prior_posture_dict, dict):
                prior_result = PostureEvaluationResult(**prior_posture_dict)
                prior_result.is_compliant = False
                return prior_result, anomalies
            return _fail_closed_posture(device_id, "CRITICAL: Telemetry device_id mismatch"), anomalies

        candidate_posture = PostureEvaluator.evaluate(supplied_telemetry)
        prior_noncompliant = isinstance(prior_posture_dict, dict) and not prior_posture_dict.get("is_compliant", True)
        prior_tampered = "POSTURE_TAMPER" in session_anomalies

        # 2. Prevent a noncompliant/tampered session from self-healing via unattested client JSON
        if (prior_noncompliant or prior_tampered) and candidate_posture.is_compliant:
            _add_tamper()
            if isinstance(prior_posture_dict, dict):
                return PostureEvaluationResult(**prior_posture_dict), anomalies
            return _fail_closed_posture(device_id, "CRITICAL: Rejected unattested posture compliance claim"), anomalies

        # 3. Record legitimate telemetry update (e.g., mid-session posture degradation)
        metadata["device_telemetry"] = supplied_telemetry.model_dump()
        metadata["posture"] = candidate_posture.model_dump()
        if supplied_telemetry.jailbroken_or_rooted or (is_registered_device and not supplied_telemetry.client_cert_valid):
            _add_tamper()
        return candidate_posture, anomalies

    # No client telemetry supplied (e.g., GET/POST protected workload calls)
    if isinstance(prior_telemetry_dict, dict):
        if prior_telemetry_dict.get("device_id") != device_id:
            _add_tamper()
            return _fail_closed_posture(device_id, "CRITICAL: Stored telemetry device_id mismatch"), anomalies
        stored_telemetry = DeviceTelemetry(**prior_telemetry_dict)
        posture_result = PostureEvaluator.evaluate(stored_telemetry)
        metadata["posture"] = posture_result.model_dump()
        if stored_telemetry.jailbroken_or_rooted or (is_registered_device and not stored_telemetry.client_cert_valid):
            _add_tamper()
        return posture_result, anomalies

    if isinstance(prior_posture_dict, dict):
        return PostureEvaluationResult(**prior_posture_dict), anomalies

    # Fail closed when no posture telemetry exists on the session (do NOT classify missing data as POSTURE_TAMPER)
    return _fail_closed_posture(device_id, "HIGH: No endpoint posture telemetry recorded for session"), anomalies


async def _evaluate_abac_and_trust(
    *,
    username: str,
    role: str,
    device_id: str,
    session_id: str,
    mfa_verified: bool,
    resolved_ip: str,
    trusted_zone: str,
    country: str,
    session_created_at: float,
    last_mfa_at: Optional[float],
    current_trust_score: float,
    posture_result: PostureEvaluationResult,
    anomalies: List[str],
    resource_path: str,
    action: str,
    claimed_source_zone: Optional[str] = None,
    audit_allow: bool = True,
) -> Dict[str, Any]:
    eval_anomalies = list(anomalies)
    if siem_detector.is_device_quarantined(device_id) and "DEVICE_QUARANTINED" not in eval_anomalies:
        eval_anomalies.append("DEVICE_QUARANTINED")
    if siem_detector.is_ip_quarantined(resolved_ip) and "IP_QUARANTINED" not in eval_anomalies:
        eval_anomalies.append("IP_QUARANTINED")

    eval_ctx = TrustEvaluationContext(
        username=username,
        role=role,
        mfa_verified=mfa_verified,
        posture_result=posture_result,
        source_ip=resolved_ip,
        source_country=country,
        request_path=resource_path,
        session_created_at=session_created_at,
        last_mfa_at=last_mfa_at,
        anomalies_detected=eval_anomalies,
    )
    trust_eval = TrustEngine.calculate_trust_score(eval_ctx)
    effective_trust = min(
        float(trust_eval["trust_score"]),
        float(current_trust_score),
    )
    trust_eval["trust_score"] = effective_trust

    # Reject explicit client source-zone claims that do not match the server-derived trusted zone
    if claimed_source_zone is not None and claimed_source_zone != trusted_zone:
        pdp_decision = {
            "decision": "DENY",
            "policy_id": "SOURCE_ZONE_MISMATCH",
            "reason": (
                f"Source Zone Spoofing Rejected: Claimed zone '{claimed_source_zone}' "
                f"does not match trusted session zone '{trusted_zone}'"
            ),
            "resource": resource_path,
            "action": (action or "").strip().upper(),
            "trust_score": effective_trust,
        }
    else:
        _pdp_t0 = time.perf_counter()
        pdp_decision = pdp_engine.evaluate(
            username=username,
            role=role,
            mfa_verified=mfa_verified,
            trust_score=effective_trust,
            is_device_compliant=posture_result.is_compliant,
            resource_path=resource_path,
            action=action,
            source_zone=trusted_zone,
            anomalies=eval_anomalies,
        )
        ReportGenerator.record_policy_latency((time.perf_counter() - _pdp_t0) * 1000.0)

    siem_access = siem_detector.record_access_event(
        username=username,
        role=role,
        resource=resource_path,
        decision=pdp_decision["decision"],
        source_ip=resolved_ip,
        device_id=device_id,
        action=action,
        source_zone=trusted_zone,
        target_zone=pdp_decision.get("target_zone"),
        trust_score=effective_trust,
    )
    for s_alert in siem_access["alerts"]:
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": s_alert})

    if pdp_decision["decision"] == "QUARANTINE":
        update_session_trust(session_id, effective_trust, status="QUARANTINED")
        await ws_manager.disconnect_session(session_id, code=1008)
    else:
        update_session_trust(session_id, effective_trust)

    enforcement = MicroSegmentationGateway.enforce_pdp_decision(
        pdp_decision=pdp_decision,
        source_zone=trusted_zone,
        source_ip=resolved_ip,
        username=username,
        role=role,
        trust_score=effective_trust,
        port=443,
        session_id=session_id,
    )
    flow = enforcement["flow"]

    if audit_allow or pdp_decision["decision"] != "ALLOW":
        evt = log_audit_event(
            username=username,
            role=role,
            resource=resource_path,
            decision=pdp_decision["decision"],
            trust_score=effective_trust,
            device_id=device_id,
            reason=pdp_decision["reason"],
            source_ip=resolved_ip,
            action=action,
            session_id=session_id,
            policy_id=pdp_decision["policy_id"],
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "TRAFFIC_FLOW", "payload": flow})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": get_sanitized_telemetry_sessions()})

    return {
        "decision": pdp_decision["decision"],
        "reason": pdp_decision["reason"],
        "trust": trust_eval,
        "posture": posture_result,
        "microsegmentation_flow": flow,
        "network_enforcement": enforcement,
        "policy_id": pdp_decision["policy_id"],
    }


async def _evaluate_ztna_access(
    *,
    context: Dict[str, Any],
    resource_path: str,
    action: str,
    request: Optional[Request] = None,
    claimed_source_zone: Optional[str] = None,
    device_telemetry: Optional[DeviceTelemetry] = None,
    audit_allow: bool = True,
) -> Dict[str, Any]:
    username = context["username"]
    role = context["role"]
    device_id = context["device_id"]
    session = context["session"]
    mfa_verified = bool(session.get("mfa_verified", False))
    metadata = session.setdefault("metadata", {})

    # Derive IP and source zone from trusted server-side state / peer socket, never from client zone claims
    session_ip = session.get("source_ip") or "0.0.0.0"
    peer_host = request.client.host if (request and request.client) else None
    if peer_host in ("testclient", "127.0.0.1", "::1"):
        resolved_ip = session_ip
    elif _is_ip_in_networks(peer_host, _get_trusted_proxy_networks()):
        forwarded_ip = _extract_forwarded_client_ip(request, _get_trusted_proxy_networks())
        resolved_ip = forwarded_ip or session_ip
    else:
        resolved_ip = _resolve_trusted_client_ip(request, session_ip)
    trusted_zone = metadata.get("source_zone") or _derive_source_zone_from_ip(resolved_ip)

    posture_result, anomalies = _resolve_session_posture(session, device_id, device_telemetry)
    return await _evaluate_abac_and_trust(
        username=username,
        role=role,
        device_id=device_id,
        session_id=session["session_id"],
        mfa_verified=mfa_verified,
        resolved_ip=resolved_ip,
        trusted_zone=trusted_zone,
        country=metadata.get("country", "US"),
        session_created_at=session["created_at"],
        last_mfa_at=session.get("last_mfa_at"),
        current_trust_score=float(session.get("current_trust_score", 0.0)),
        posture_result=posture_result,
        anomalies=anomalies,
        resource_path=resource_path,
        action=action,
        claimed_source_zone=claimed_source_zone,
        audit_allow=audit_allow,
    )


async def _enforce_protected_access(
    *,
    context: Dict[str, Any],
    resource_path: str,
    action: str,
    request: Optional[Request] = None,
    claimed_source_zone: Optional[str] = None,
    audit_allow: bool = True,
) -> Dict[str, Any]:
    evaluation = await _evaluate_ztna_access(
        context=context,
        resource_path=resource_path,
        action=action,
        request=request,
        claimed_source_zone=claimed_source_zone,
        audit_allow=audit_allow,
    )
    if evaluation["decision"] != "ALLOW":
        raise HTTPException(status_code=403, detail=evaluation["reason"])
    return evaluation


@app.post("/api/access/evaluate")
async def evaluate_access_request(
    req: PolicyEvaluationRequest,
    request: Request,
    context: Dict[str, Any] = Depends(get_current_ztna_context)
):
    return await _evaluate_ztna_access(
        context=context,
        resource_path=req.resource,
        action=req.action,
        request=request,
        claimed_source_zone=req.source_zone,
        device_telemetry=req.device_telemetry,
    )

# ----------------- Micro-segmentation & Network Endpoints ----------------- #
@app.get("/api/network/zones")
async def get_zones(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/network/zones",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return MicroSegmentationGateway.get_zone_topology()

@app.get("/api/network/flows")
async def get_flows(
    request: Request,
    limit: int = Query(50, ge=1, le=100),
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/network/flows",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return MicroSegmentationGateway.get_traffic_flows(limit)

_VALID_SIM_ROLES = {"ADMIN", "FINANCE", "HR", "EMPLOYEE", "GUEST"}
_VALID_ALLOWLIST_ROLES = _VALID_SIM_ROLES | {"*"}


@app.post("/api/network/simulate-flow")
async def simulate_flow(
    request: Request,
    source_zone: str = Query("USER_CORPORATE"),
    dest_zone: str = Query("FINANCE_ZONE"),
    port: int = Query(443, ge=1, le=65535),
    has_token: bool = Query(False),
    trust_score: float = Query(0.0, ge=0.0, le=100.0),
    user_role: Optional[str] = Query(None),
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    if not _is_simulator_enabled():
        raise HTTPException(
            status_code=403,
            detail="Security simulator is disabled in the current environment",
        )

    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/network/simulate-flow",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )

    norm_source_zone = source_zone.strip() if isinstance(source_zone, str) else ""
    norm_dest_zone = dest_zone.strip() if isinstance(dest_zone, str) else ""
    if norm_source_zone not in NETWORK_ZONES or norm_dest_zone not in NETWORK_ZONES:
        raise HTTPException(status_code=400, detail="Invalid source or destination network zone")

    norm_role: Optional[str] = None
    if user_role is not None and str(user_role).strip():
        norm_role = str(user_role).strip().upper()
        if norm_role not in _VALID_SIM_ROLES:
            raise HTTPException(status_code=400, detail="Invalid user_role for flow simulation")

    source_ip = ZONE_DEFAULT_IPS.get(norm_source_zone, "10.0.2.77")
    if norm_source_zone == "USER_CORPORATE" and not has_token and port == 443:
        source_ip = "10.0.2.77"
    dest_ip = ZONE_DEFAULT_IPS.get(norm_dest_zone, "10.0.4.10")
    if norm_dest_zone == "FINANCE_ZONE" and port == 443 and not has_token:
        dest_ip = "10.0.4.10"

    flow = MicroSegmentationGateway.inspect_flow(
        source_zone=norm_source_zone,
        dest_zone=norm_dest_zone,
        source_ip=source_ip,
        dest_ip=dest_ip,
        port=port,
        has_ztna_token=has_token,
        trust_score=trust_score,
        user_role=norm_role,
    )

    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource="/api/network/simulate-flow",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"SIMULATE_FLOW executed by {context['username']}: {norm_source_zone} -> {norm_dest_zone}:{port}",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
        session_id=session["session_id"],
        policy_id="POL-SIM-002",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "TRAFFIC_FLOW", "payload": flow})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return flow


@app.get("/api/network/nftables")
async def get_nftables_status(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/network/zones",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return nft_enforcer.get_status(allowlist_manager.list_rules())


@app.get("/api/network/matrix")
async def get_zone_matrix(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/network/zones",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return allowlist_manager.get_zone_matrix()


@app.get("/api/network/allowlist")
async def list_allowlist_rules(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/network/zones",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return allowlist_manager.list_rules()


@app.post("/api/network/allowlist")
async def create_allowlist_rule(
    rule_req: AllowlistRuleRequest,
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/policies",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    valid_zones = set(NETWORK_ZONES.keys()) | {"*"}
    src_zone = rule_req.source_zone.strip()
    dst_zone = rule_req.dest_zone.strip()
    if src_zone not in valid_zones or dst_zone not in NETWORK_ZONES:
        raise HTTPException(status_code=400, detail="Invalid source_zone or dest_zone for allowlist rule")

    proto = rule_req.protocol.strip().upper()
    if proto not in {"TCP", "UDP"}:
        raise HTTPException(status_code=400, detail="Allowlist protocol must be TCP or UDP")

    clean_ports = [int(p) for p in rule_req.ports if isinstance(p, int) and 1 <= p <= 65535]
    if not clean_ports:
        raise HTTPException(status_code=400, detail="At least one valid TCP/UDP port (1-65535) is required")

    if not (0.0 <= float(rule_req.min_trust) <= 100.0):
        raise HTTPException(status_code=400, detail="min_trust must be between 0 and 100")

    clean_roles = [str(r).strip().upper() for r in rule_req.allowed_roles if str(r).strip()]
    if not clean_roles or any(r not in _VALID_ALLOWLIST_ROLES for r in clean_roles):
        raise HTTPException(status_code=400, detail="Invalid allowed_roles entry")

    rule_payload = rule_req.model_dump()
    rule_payload.update({
        "source_zone": src_zone,
        "dest_zone": dst_zone,
        "protocol": proto,
        "ports": clean_ports,
        "allowed_roles": clean_roles,
    })
    created = allowlist_manager.add_or_update_rule(rule_payload)
    rules = allowlist_manager.list_rules()
    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource="/api/network/allowlist",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"ALLOWLIST_RULE_CREATED '{created['id']}' ({src_zone} -> {dst_zone})",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
        session_id=session["session_id"],
        policy_id="POL-ADM-001",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "ALLOWLIST_UPDATED", "payload": rules})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(rules)})
    return {"status": "success", "rule": created}


@app.post("/api/network/allowlist/{rule_id}/toggle")
async def toggle_allowlist_rule(
    rule_id: str,
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/policies/*",
        action="PUT",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    updated = allowlist_manager.toggle_rule(rule_id)
    if not updated:
        raise HTTPException(status_code=404, detail=f"Allowlist rule '{rule_id}' not found")
    rules = allowlist_manager.list_rules()
    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource=f"/api/network/allowlist/{rule_id}/toggle",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"ALLOWLIST_RULE_TOGGLED '{rule_id}' -> enabled={updated.get('enabled')}",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="PUT",
        session_id=session["session_id"],
        policy_id="POL-ADM-002",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "ALLOWLIST_UPDATED", "payload": rules})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(rules)})
    return {"status": "success", "rule": updated}


@app.delete("/api/network/allowlist/{rule_id}")
async def delete_allowlist_rule(
    rule_id: str,
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/policies/*",
        action="DELETE",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    deleted = allowlist_manager.delete_rule(rule_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Allowlist rule '{rule_id}' not found")
    rules = allowlist_manager.list_rules()
    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource=f"/api/network/allowlist/{rule_id}",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"ALLOWLIST_RULE_DELETED '{rule_id}'",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="DELETE",
        session_id=session["session_id"],
        policy_id="POL-ADM-002",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "ALLOWLIST_UPDATED", "payload": rules})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(rules)})
    return {"status": "success", "deleted": rule_id}


@app.post("/api/network/quarantine")
async def quarantine_network_ip(
    request: Request,
    ip: str = Query(..., min_length=1, max_length=64),
    reason: str = Query("SecOps Manual nftables Drop", max_length=160),
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/clear-quarantine",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    try:
        validated_ip = str(ipaddress.ip_address(ip.strip()))
    except ValueError:
        raise HTTPException(status_code=400, detail="Valid IPv4 or IPv6 address is required for quarantine")

    clean_reason = _sanitize_text(reason).strip() or "SecOps Manual nftables Drop"
    siem_detector.quarantine_ip(validated_ip, reason=clean_reason, severity="HIGH")
    nft_entry = nft_enforcer.quarantine_ip(validated_ip, reason=clean_reason)

    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource="/api/network/quarantine",
        decision="QUARANTINE",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"NETWORK_IP_QUARANTINED '{validated_ip}': {clean_reason}",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
        session_id=session["session_id"],
        policy_id="POL-SIEM-003",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return {"status": "success", "quarantined": nft_entry}


@app.post("/api/network/test-lateral-movement")
async def run_lateral_movement_tests(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    if not _is_simulator_enabled():
        raise HTTPException(
            status_code=403,
            detail="Security simulator is disabled in the current environment",
        )
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/network/simulate-flow",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    suite_report = MicroSegmentationGateway.run_lateral_movement_suite()
    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource="/api/network/test-lateral-movement",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"LATERAL_MOVEMENT_SUITE passed {suite_report['passed']}/{suite_report['total_tests']}",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
        session_id=session["session_id"],
        policy_id="POL-SIM-002",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return suite_report

# ----------------- Policy Management ----------------- #
@app.get("/api/policies")
async def get_policies(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/policies",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return pdp_engine.list_policies()

@app.post("/api/policies")
async def create_policy(
    policy_data: Dict[str, Any],
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/policies",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    session = context["session"]
    target_id = policy_data.get("id") if isinstance(policy_data, dict) else None
    try:
        created = pdp_engine.create_policy(policy_data)
    except ProtectedPolicyError as exc:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource="/api/policies",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"CREATE_POLICY rejected: {exc}",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="POST",
            session_id=session["session_id"],
            policy_id=str(target_id) if target_id else None,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=403, detail=str(exc))
    except PolicyConflictError as exc:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource="/api/policies",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"CREATE_POLICY conflict: {exc}",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="POST",
            session_id=session["session_id"],
            policy_id=str(target_id) if target_id else None,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=409, detail=str(exc))
    except PolicyValidationError as exc:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource="/api/policies",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"CREATE_POLICY invalid payload: {exc}",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="POST",
            session_id=session["session_id"],
            policy_id=str(target_id) if target_id else None,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=400, detail=str(exc))

    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource="/api/policies",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"CREATE_POLICY succeeded for '{created['id']}' ({created['resource']})",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
        session_id=session["session_id"],
        policy_id=created["id"],
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "POLICIES_UPDATED", "payload": pdp_engine.list_policies()})
    return {
        "status": "success",
        "message": f"Policy {created['id']} created successfully",
        "policy": created,
    }

@app.put("/api/policies/{policy_id}")
async def update_policy(
    policy_id: str,
    policy_data: Dict[str, Any],
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path=f"/api/policies/{policy_id}",
        action="PUT",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    session = context["session"]
    try:
        updated = pdp_engine.update_policy(policy_id, policy_data, strict=True)
    except ProtectedPolicyError as exc:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource=f"/api/policies/{policy_id}",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"UPDATE_POLICY rejected: {exc}",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="PUT",
            session_id=session["session_id"],
            policy_id=policy_id,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=403, detail=str(exc))
    except PolicyValidationError as exc:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource=f"/api/policies/{policy_id}",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"UPDATE_POLICY invalid payload: {exc}",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="PUT",
            session_id=session["session_id"],
            policy_id=policy_id,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=400, detail=str(exc))

    if not updated:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource=f"/api/policies/{policy_id}",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"UPDATE_POLICY failed: Policy '{policy_id}' not found",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="PUT",
            session_id=session["session_id"],
            policy_id=policy_id,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=404, detail=f"Policy '{policy_id}' not found")

    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource=f"/api/policies/{policy_id}",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"UPDATE_POLICY succeeded for '{policy_id}'",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="PUT",
        session_id=session["session_id"],
        policy_id=policy_id,
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "POLICIES_UPDATED", "payload": pdp_engine.list_policies()})
    return {
        "status": "success",
        "message": f"Policy {policy_id} updated successfully",
        "policy": pdp_engine.get_policy_by_id(policy_id),
    }

@app.delete("/api/policies/{policy_id}")
async def delete_policy(
    policy_id: str,
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path=f"/api/policies/{policy_id}",
        action="DELETE",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    session = context["session"]
    try:
        deleted = pdp_engine.delete_policy(policy_id)
    except ProtectedPolicyError as exc:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource=f"/api/policies/{policy_id}",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"DELETE_POLICY rejected: {exc}",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="DELETE",
            session_id=session["session_id"],
            policy_id=policy_id,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=403, detail=str(exc))

    if not deleted:
        evt = log_audit_event(
            username=context["username"],
            role=context["role"],
            resource=f"/api/policies/{policy_id}",
            decision="DENY",
            trust_score=eval_res["trust"]["trust_score"],
            device_id=context["device_id"],
            reason=f"DELETE_POLICY failed: Policy '{policy_id}' not found",
            source_ip=session.get("source_ip") or "127.0.0.1",
            action="DELETE",
            session_id=session["session_id"],
            policy_id=policy_id,
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=404, detail=f"Policy '{policy_id}' not found")

    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource=f"/api/policies/{policy_id}",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"DELETE_POLICY succeeded for '{policy_id}'",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="DELETE",
        session_id=session["session_id"],
        policy_id=policy_id,
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "POLICIES_UPDATED", "payload": pdp_engine.list_policies()})
    return {"status": "success", "message": f"Policy {policy_id} deleted successfully"}

# ----------------- SIEM & Threat Intelligence ----------------- #
class IncidentStatusRequest(BaseModel):
    status: str
    actor: str = "SecOps"
    notes: str = ""

@app.get("/api/siem/alerts")
async def get_alerts(
    request: Request,
    limit: int = Query(50, ge=1, le=200),
    severity: Optional[str] = None,
    threat_type: Optional[str] = None,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/alerts",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return [
        _sanitize_siem_alert(alert)
        for alert in siem_detector.get_alerts(limit=limit, severity=severity, threat_type=threat_type)
    ]

@app.post("/api/siem/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/clear-quarantine",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    alert = siem_detector.acknowledge_alert(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail=f"Alert '{alert_id}' not found")
    return {"status": "success", "alert": _sanitize_siem_alert(alert)}

@app.get("/api/siem/incidents")
async def get_incidents(
    request: Request,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = Query(50, ge=1, le=200),
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/alerts",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return siem_detector.get_incidents(status=status, severity=severity, limit=limit)

@app.get("/api/siem/incidents/{incident_id}")
async def get_incident_detail(
    incident_id: str,
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/alerts",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    inc = siem_detector.get_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found")
    return inc

@app.post("/api/siem/incidents/{incident_id}/status")
async def update_incident_status(
    incident_id: str,
    req: IncidentStatusRequest,
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/clear-quarantine",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    try:
        inc = siem_detector.update_incident_status(
            incident_id, status=req.status, actor=req.actor, notes=req.notes
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found")
    await ws_manager.broadcast({"type": "INCIDENT_UPDATED", "payload": inc})
    return {"status": "success", "incident": inc}

@app.get("/api/siem/summary")
async def get_siem_summary(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/alerts",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return siem_detector.get_threat_summary()

@app.get("/api/siem/quarantined")
async def get_quarantined(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/quarantined",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    details = siem_detector.get_quarantined_details()
    details["ips"] = sorted(details["ips"])
    details["devices"] = sorted(details["devices"])
    return details

@app.post("/api/siem/clear-quarantine")
async def clear_quarantine(
    request: Request,
    entity: str = Query(..., min_length=1, max_length=128),
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    eval_res = await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/clear-quarantine",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    cleaned_entity = _validate_quarantine_entity(entity)
    was_quarantined = (
        siem_detector.is_ip_quarantined(cleaned_entity)
        or siem_detector.is_device_quarantined(cleaned_entity)
    )
    siem_detector.clear_quarantine(cleaned_entity)
    nft_enforcer.release_quarantine(cleaned_entity)

    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource="/api/siem/clear-quarantine",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"CLEAR_QUARANTINE executed by {context['username']} for '{cleaned_entity}'",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
        session_id=session["session_id"],
        policy_id="POL-SIEM-003",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "QUARANTINE_CLEARED", "payload": cleaned_entity})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return {
        "status": "success",
        "message": f"Quarantine lifted for {cleaned_entity}",
        "cleared": was_quarantined,
    }

# ----------------- Simulated Enterprise Workloads ----------------- #
@app.get("/api/public/announcements")
def get_public_announcements():
    return {"data": services.PUBLIC_ANNOUNCEMENTS}

@app.get("/api/protected/hr/directory")
async def get_hr_directory(
    request: Request,
    context: Dict[str, Any] = Depends(get_current_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/protected/hr/directory",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.HR_EMPLOYEE_DIRECTORY
    }

@app.get("/api/protected/hr/payroll")
async def get_hr_payroll(
    request: Request,
    context: Dict[str, Any] = Depends(get_current_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/protected/hr/payroll",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.HR_PAYROLL_RECORDS
    }

@app.get("/api/protected/finance/accounts")
async def get_finance_accounts(
    request: Request,
    context: Dict[str, Any] = Depends(get_current_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/protected/finance/accounts",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.FINANCIAL_ACCOUNTS
    }

@app.post("/api/protected/finance/transfer")
async def dispatch_wire_transfer(
    transfer_data: Dict[str, Any],
    request: Request,
    context: Dict[str, Any] = Depends(get_current_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/protected/finance/transfer",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return {
        "status": "DISPATCHED",
        "transfer_id": f"WIRE-{int(time.time())}",
        "authorized_by": context["username"],
        "amount": transfer_data.get("amount", "$150,000.00"),
        "destination": transfer_data.get("destination", "Federal Reserve Wire"),
        "timestamp": time.time()
    }

@app.get("/api/protected/admin/cluster-health")
async def get_admin_nodes(
    request: Request,
    context: Dict[str, Any] = Depends(get_current_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/protected/admin/cluster-health",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.K8S_INFRASTRUCTURE_NODES
    }

# ----------------- Scenario Simulator Endpoints ----------------- #
@app.get("/api/simulator/scenarios")
async def list_simulator_scenarios(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/siem/alerts",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return simulator.list_scenarios()

@app.post("/api/simulator/run/{scenario_id}")
async def run_scenario(
    scenario_id: str,
    request: Request,
    username: Optional[str] = None,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    if not _is_simulator_enabled():
        raise HTTPException(
            status_code=403,
            detail="Security simulator is disabled in the current environment",
        )

    eval_res = await _enforce_protected_access(
        context=context,
        resource_path=f"/api/simulator/run/{scenario_id}",
        action="POST",
        request=request,
        claimed_source_zone=x_source_zone,
    )

    if scenario_id not in _SUPPORTED_SIMULATOR_SCENARIOS:
        raise HTTPException(status_code=404, detail="Unknown simulation scenario identifier")

    res = simulator.run_scenario(scenario_id, target_username=username)

    session = context["session"]
    evt = log_audit_event(
        username=context["username"],
        role=context["role"],
        resource=f"/api/simulator/run/{scenario_id}",
        decision="ALLOW",
        trust_score=eval_res["trust"]["trust_score"],
        device_id=context["device_id"],
        reason=f"SIMULATOR_EXECUTED scenario '{scenario_id}' by {context['username']}",
        source_ip=session.get("source_ip") or "127.0.0.1",
        action="POST",
        session_id=session["session_id"],
        policy_id="POL-SIM-001",
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "SCENARIO_EXECUTED", "payload": res})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": get_sanitized_telemetry_sessions()})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    await ws_manager.broadcast({"type": "STATS_UPDATED", "payload": get_telemetry_metrics()})
    return res

# ----------------- Audit Logs & Security Reports ----------------- #
@app.get("/api/audit/logs")
async def get_audit_logs(
    request: Request,
    limit: int = Query(50, ge=1, le=200),
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/audit/logs",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
        audit_allow=False,
    )
    return [_sanitize_audit_log_entry(entry) for entry in AUDIT_LOGS[:limit]]

@app.get("/api/reports/nist")
async def get_nist_report(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/reports/nist",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    sanitized_logs = [_sanitize_audit_log_entry(entry) for entry in AUDIT_LOGS]
    sanitized_alerts = [_sanitize_siem_alert(alert) for alert in siem_detector.alerts]
    # Preserve containment metadata safely for internal NIST scoring
    for s_alert, raw_alert in zip(sanitized_alerts, siem_detector.alerts):
        if "auto_contained" in raw_alert:
            s_alert["auto_contained"] = raw_alert["auto_contained"]
        if "device_id" in raw_alert:
            s_alert["device_id"] = raw_alert["device_id"]
    rules = allowlist_manager.list_rules()
    return ReportGenerator.generate_nist_compliance_report(
        sanitized_logs,
        sanitized_alerts,
        incidents=siem_detector.get_incidents(limit=200),
        policies=pdp_engine.list_policies(),
        allowlist_rules=rules,
        nftables_status=nft_enforcer.get_status(rules),
        active_sessions=get_sanitized_telemetry_sessions(include_inactive=False),
        quarantined_ips=list(siem_detector.quarantined_ips),
        quarantined_devices=list(siem_detector.quarantined_devices),
        traffic_flows=MicroSegmentationGateway.get_traffic_flows(100),
    )

@app.get("/api/reports/security-summary")
async def get_security_summary_report(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/reports/nist",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    sanitized_logs = [_sanitize_audit_log_entry(entry) for entry in AUDIT_LOGS]
    sanitized_alerts = [_sanitize_siem_alert(alert) for alert in siem_detector.alerts]
    return ReportGenerator.generate_security_summary_report(
        sanitized_logs,
        sanitized_alerts,
        incidents=siem_detector.get_incidents(limit=200),
        quarantine_details=siem_detector.get_quarantined_details(),
        traffic_flows=MicroSegmentationGateway.get_traffic_flows(100),
    )

@app.get("/api/reports/export/markdown")
async def export_markdown_report(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/reports/logs/csv",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    sanitized_logs = [_sanitize_audit_log_entry(entry) for entry in AUDIT_LOGS]
    sanitized_alerts = [_sanitize_siem_alert(alert) for alert in siem_detector.alerts]
    rules = allowlist_manager.list_rules()
    md = ReportGenerator.generate_markdown_report(
        sanitized_logs,
        sanitized_alerts,
        incidents=siem_detector.get_incidents(limit=200),
        policies=pdp_engine.list_policies(),
        allowlist_rules=rules,
        nftables_status=nft_enforcer.get_status(rules),
        active_sessions=get_sanitized_telemetry_sessions(include_inactive=False),
        quarantined_ips=list(siem_detector.quarantined_ips),
        quarantined_devices=list(siem_detector.quarantined_devices),
        traffic_flows=MicroSegmentationGateway.get_traffic_flows(100),
    )
    return PlainTextResponse(
        content=md,
        media_type="text/markdown",
        headers={
            "Content-Disposition": "attachment; filename=ztna_security_report.md",
            "Cache-Control": "no-store",
        },
    )

@app.get("/api/reports/logs/csv")
async def export_csv_logs(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/reports/logs/csv",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    sanitized_logs = [_sanitize_audit_log_entry(entry) for entry in AUDIT_LOGS]
    csv_data = ReportGenerator.generate_csv_logs(sanitized_logs)
    return PlainTextResponse(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=ztna_audit_logs.csv",
            "Cache-Control": "no-store",
        },
    )

@app.get("/api/reports/incidents/csv")
async def export_incidents_csv(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/reports/logs/csv",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    csv_data = ReportGenerator.generate_incidents_csv(siem_detector.get_incidents(limit=500))
    return PlainTextResponse(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=ztna_incidents.csv",
            "Cache-Control": "no-store",
        },
    )

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ztna-controller",
        "version": "2.0.0",
        "pdp_engine": "ACTIVE",
        "nftables_mode": nft_enforcer.mode,
        "zones_configured": len(NETWORK_ZONES),
    }

def get_telemetry_metrics():
    total = len(AUDIT_LOGS)
    allowed = sum(1 for l in AUDIT_LOGS if l["decision"] == "ALLOW")
    denied = sum(1 for l in AUDIT_LOGS if l["decision"] in ["DENY", "QUARANTINE", "STEP_UP_MFA"])
    avg_trust = round(sum(l["trust_score"] for l in AUDIT_LOGS) / total, 1) if total > 0 else 0.0
    active_sessions = get_sanitized_telemetry_sessions(include_inactive=False)
    return {
        "total_requests": total,
        "allowed_requests": allowed,
        "blocked_attacks": denied,
        "active_sessions": len(active_sessions),
        "avg_trust_score": avg_trust,
        "active_alerts_count": len(siem_detector.alerts),
        "quarantined_count": len(siem_detector.quarantined_ips) + len(siem_detector.quarantined_devices)
    }

@app.get("/api/telemetry/stats")
async def get_stats(
    request: Request,
    context: Dict[str, Any] = Depends(get_admin_ztna_context),
    x_source_zone: Optional[str] = Header(None),
):
    await _enforce_protected_access(
        context=context,
        resource_path="/api/telemetry/stats",
        action="GET",
        request=request,
        claimed_source_zone=x_source_zone,
    )
    return get_telemetry_metrics()
