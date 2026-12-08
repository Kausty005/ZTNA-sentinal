"""
Zero Trust Network Access (ZTNA) Controller & Policy Enforcement Gateway.
Enterprise Control Plane for Continuous Authentication, ABAC Policy, and Micro-Segmentation.
"""
from typing import Dict, Any, List, Optional
import sys
import time
import asyncio

# Gracefully handle optional C JSON extensions if blocked by OS DLL policies
for _opt_json_mod in ("ujson", "orjson"):
    try:
        __import__(_opt_json_mod)
    except ImportError:
        sys.modules.setdefault(_opt_json_mod, None)

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Header, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from .config import NETWORK_ZONES, RESOURCE_POLICIES
from .auth.idp import IdentityProvider
from .auth.tokens import (
    create_access_token, decode_access_token, get_session, 
    update_session_trust, revoke_session, list_active_sessions, ACTIVE_SESSIONS
)
from .posture.evaluator import PostureEvaluator, DeviceTelemetry
from .trust.trust_engine import TrustEngine, TrustEvaluationContext
from .policy.pdp import PolicyDecisionPoint
from .microsegmentation.gateway import MicroSegmentationGateway, ZONE_DEFAULT_IPS
from .microsegmentation.nftables_driver import nft_enforcer
from .microsegmentation.allowlist import allowlist_manager
from .siem.detector import siem_detector
from .workloads import services
from .simulator.scenarios import ScenarioSimulator
from .reports.generator import ReportGenerator

app = FastAPI(
    title="Zero Trust Network Access (ZTNA) Enterprise Controller",
    description="Continuous Authentication, Dynamic Authorization, Software-Defined Micro-Segmentation, and SIEM Telemetry",
    version="2.0.0"
)

# Enable CORS for dashboard and local clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global State
AUDIT_LOGS: List[Dict[str, Any]] = []
MAX_AUDIT_LOGS = 200
pdp_engine = PolicyDecisionPoint()

# WebSocket Manager for Real-Time Telemetry Push
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)

ws_manager = ConnectionManager()

def log_audit_event(
    username: str,
    role: str,
    resource: str,
    decision: str,
    trust_score: float,
    device_id: str,
    reason: str,
    source_ip: str = "127.0.0.1",
    action: str = "GET"
):
    event = {
        "id": f"evt_{int(time.time()*1000) % 1000000}",
        "timestamp": time.time(),
        "time_str": time.strftime("%H:%M:%S", time.localtime()),
        "username": username,
        "role": role,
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

class MfaVerifyRequest(BaseModel):
    username: str
    mfa_code: str
    session_id: str

class PolicyEvaluationRequest(BaseModel):
    resource: str
    action: str = "GET"
    source_ip: Optional[str] = "10.0.2.45"
    source_zone: Optional[str] = "USER_CORPORATE"
    device_telemetry: Optional[DeviceTelemetry] = None

# Helper dependency to extract and continuously verify bearer tokens
async def get_current_ztna_context(
    authorization: Optional[str] = Header(None),
    x_device_id: Optional[str] = Header("DEV-CORP-WIN-02")
) -> Dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or malformed ZTNA Bearer authorization token")
    
    token = authorization.split(" ")[1]
    claims = decode_access_token(token)
    if not claims:
        raise HTTPException(status_code=401, detail="Invalid, expired, or tampered ZTNA token")
    
    session = get_session(claims.get("session_id", ""))
    if not session or session["status"] == "REVOKED":
        raise HTTPException(status_code=401, detail="ZTNA session has been revoked or terminated")
    if session["status"] == "QUARANTINED":
        raise HTTPException(status_code=403, detail="ZTNA session quarantined due to active security threat")

    resolved_device_id = claims.get("device_id", x_device_id)
    if resolved_device_id and siem_detector.is_device_quarantined(resolved_device_id):
        raise HTTPException(status_code=403, detail="Client device is currently quarantined due to active security threat")

    return {
        "username": claims["sub"],
        "role": claims["role"],
        "device_id": resolved_device_id,
        "session": session,
        "mfa_verified": session.get("mfa_verified", False)
    }

# ----------------- WebSocket ----------------- #
@app.websocket("/ws/telemetry")
async def websocket_telemetry_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        # Send initial state snapshot on connect
        await websocket.send_json({
            "type": "INITIAL_SNAPSHOT",
            "payload": {
                "stats": get_telemetry_metrics(),
                "recent_logs": AUDIT_LOGS[:20],
                "active_sessions": list_active_sessions(),
                "recent_alerts": siem_detector.get_alerts(15),
                "traffic_flows": MicroSegmentationGateway.get_traffic_flows(30),
                "network_topology": MicroSegmentationGateway.get_zone_topology(),
                "allowlist_rules": allowlist_manager.list_rules()
            }
        })
        while True:
            # Keep socket alive and accept ping/pong or client action requests
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)

# ----------------- Authentication Endpoints ----------------- #
@app.post("/api/auth/login")
async def login(req: LoginRequest):
    # Check if IP or device is in quarantine
    if siem_detector.is_ip_quarantined(req.source_ip):
        raise HTTPException(
            status_code=403,
            detail="Client IP is currently under automated quarantine due to suspicious brute force activity"
        )
    req_device_id = req.device_telemetry.device_id if req.device_telemetry else None
    if req_device_id and siem_detector.is_device_quarantined(req_device_id):
        raise HTTPException(
            status_code=403,
            detail="Client device is currently under automated quarantine due to security threat"
        )

    auth_result = IdentityProvider.authenticate(req.username, req.password)

    # Check threat detector for brute force / spraying tracking
    alert = siem_detector.record_login_attempt(
        req.source_ip,
        req.username,
        auth_result["authenticated"],
        country=req.country,
        device_id=req_device_id,
    )
    if alert:
        if siem_detector.is_ip_quarantined(req.source_ip):
            nft_enforcer.quarantine_ip(req.source_ip, reason=alert["threat_type"])
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": alert})
        await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})

    if not auth_result["authenticated"]:
        # Log failed access event
        evt = log_audit_event(
            username=req.username,
            role="UNKNOWN",
            resource="/api/auth/login",
            decision="DENY",
            trust_score=0.0,
            device_id=req_device_id or "UNKNOWN",
            reason=auth_result["error"],
            source_ip=req.source_ip
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=401, detail=auth_result["error"])

    # Device Posture Evaluation
    telemetry = req.device_telemetry or DeviceTelemetry(device_id=auth_result["assigned_device_id"])
    if siem_detector.is_device_quarantined(telemetry.device_id):
        raise HTTPException(
            status_code=403,
            detail="Assigned client device is currently under automated quarantine"
        )
    posture_result = PostureEvaluator.evaluate(telemetry)

    # Impossible Travel Check
    travel_alert = siem_detector.check_impossible_travel(
        req.username, req.country, req.source_ip, device_id=telemetry.device_id
    )
    if travel_alert:
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": travel_alert})

    # Behavioral Anomaly Analysis
    beh_analysis = siem_detector.analyze_behavior(
        username=req.username,
        role=auth_result["role"],
        device_id=telemetry.device_id,
        source_ip=req.source_ip,
        country=req.country,
        resource="/api/auth/login",
        update_baseline=not bool(travel_alert),
    )
    for b_alert in beh_analysis["alerts"]:
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": b_alert})

    anomalies = list(beh_analysis["anomalies_detected"])
    if travel_alert:
        anomalies.append("IMPOSSIBLE_TRAVEL")

    # Trust Score Computation
    ctx = TrustEvaluationContext(
        username=req.username,
        role=auth_result["role"],
        mfa_verified=not auth_result["mfa_required"],
        posture_result=posture_result,
        source_ip=req.source_ip,
        source_country=req.country,
        anomalies_detected=anomalies,
    )
    trust = TrustEngine.calculate_trust_score(ctx)

    # Issue Session Token
    token_resp = create_access_token(
        username=req.username,
        role=auth_result["role"],
        device_id=telemetry.device_id,
        initial_trust_score=trust["trust_score"],
        mfa_verified=not auth_result["mfa_required"]
    )

    evt = log_audit_event(
        username=req.username,
        role=auth_result["role"],
        resource="/api/auth/login",
        decision="ALLOW",
        trust_score=trust["trust_score"],
        device_id=telemetry.device_id,
        reason=f"Authentication successful. Posture={posture_result.status}, Trust={trust['trust_score']}",
        source_ip=req.source_ip
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": list_active_sessions()})

    return {
        "status": "success",
        "auth": auth_result,
        "token": token_resp,
        "posture": posture_result,
        "trust": trust
    }

@app.post("/api/auth/mfa/verify")
async def verify_mfa(req: MfaVerifyRequest):
    session = get_session(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    valid = IdentityProvider.verify_mfa(req.username, req.mfa_code)
    if not valid:
        evt = log_audit_event(
            username=req.username,
            role=session["role"],
            resource="/api/auth/mfa/verify",
            decision="DENY",
            trust_score=session["current_trust_score"],
            device_id=session["device_id"],
            reason="Invalid MFA verification code provided"
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        raise HTTPException(status_code=401, detail="Invalid MFA verification code. Expected demo code '123456'")

    # Elevate trust score upon MFA success (+15 pts)
    new_trust = min(100.0, session["current_trust_score"] + 15.0)
    update_session_trust(req.session_id, new_trust, status="ACTIVE")
    session["mfa_verified"] = True

    evt = log_audit_event(
        username=req.username,
        role=session["role"],
        resource="/api/auth/mfa/verify",
        decision="ALLOW",
        trust_score=new_trust,
        device_id=session["device_id"],
        reason="MFA challenge verified successfully. Trust score elevated."
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": list_active_sessions()})

    return {
        "status": "success",
        "message": "MFA verified. Step-Up authentication complete.",
        "elevated_trust_score": new_trust
    }

@app.get("/api/auth/users")
def get_users():
    return IdentityProvider.list_users()

@app.get("/api/auth/sessions")
def get_sessions():
    return list_active_sessions()

# ----------------- Access Evaluation & Continuous Verification ----------------- #
@app.post("/api/access/evaluate")
async def evaluate_access_request(
    req: PolicyEvaluationRequest,
    context: Dict[str, Any] = Depends(get_current_ztna_context)
):
    username = context["username"]
    role = context["role"]
    device_id = context["device_id"]
    session = context["session"]
    mfa_verified = context["mfa_verified"]

    # 1. Continuous Trust Re-calculation (factoring in time decay!)
    telemetry = req.device_telemetry or DeviceTelemetry(device_id=device_id)
    posture_result = PostureEvaluator.evaluate(telemetry)

    eval_ctx = TrustEvaluationContext(
        username=username,
        role=role,
        mfa_verified=mfa_verified,
        posture_result=posture_result,
        source_ip=req.source_ip or "10.0.2.45",
        request_path=req.resource,
        session_created_at=session["created_at"]
    )
    trust_eval = TrustEngine.calculate_trust_score(eval_ctx)
    current_trust = trust_eval["trust_score"]

    # Update session state with decayed/re-evaluated trust
    update_session_trust(session["session_id"], current_trust)

    # 2. Evaluate Policy Decision Point (PDP) and record real latency
    _pdp_t0 = time.perf_counter()
    pdp_decision = pdp_engine.evaluate(
        username=username,
        role=role,
        mfa_verified=mfa_verified,
        trust_score=current_trust,
        is_device_compliant=posture_result.is_compliant,
        resource_path=req.resource,
        action=req.action,
        source_zone=req.source_zone or "USER_CORPORATE"
    )
    ReportGenerator.record_policy_latency((time.perf_counter() - _pdp_t0) * 1000.0)

    # 3. SIEM Behavioral & Access Pattern Inspection
    siem_access = siem_detector.record_access_event(
        username=username,
        role=role,
        resource=req.resource,
        decision=pdp_decision["decision"],
        source_ip=req.source_ip or "10.0.2.45",
        device_id=device_id,
        action=req.action,
        source_zone=req.source_zone or "USER_CORPORATE",
        target_zone=pdp_decision.get("target_zone"),
        trust_score=current_trust,
    )
    for s_alert in siem_access["alerts"]:
        await ws_manager.broadcast({"type": "THREAT_ALERT", "payload": s_alert})

    # 4. Network Enforcement Integration (Sync PDP Decision -> nftables PEP)
    enforcement = MicroSegmentationGateway.enforce_pdp_decision(
        pdp_decision=pdp_decision,
        source_zone=req.source_zone or "USER_CORPORATE",
        source_ip=req.source_ip or "10.0.2.45",
        username=username,
        role=role,
        trust_score=current_trust,
        port=443,
        protocol="TCP",
        session_id=session["session_id"]
    )
    flow = enforcement["flow"]

    # Log to audit trail and broadcast
    evt = log_audit_event(
        username=username,
        role=role,
        resource=req.resource,
        decision=pdp_decision["decision"],
        trust_score=current_trust,
        device_id=device_id,
        reason=pdp_decision["reason"],
        source_ip=req.source_ip or "10.0.2.45",
        action=req.action
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "TRAFFIC_FLOW", "payload": flow})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": list_active_sessions()})

    return {
        "decision": pdp_decision["decision"],
        "reason": pdp_decision["reason"],
        "trust": trust_eval,
        "posture": posture_result,
        "microsegmentation_flow": flow,
        "network_enforcement": enforcement,
        "policy_id": pdp_decision["policy_id"]
    }

# ----------------- Micro-segmentation & Network Enforcement Endpoints ----------------- #
@app.get("/api/network/zones")
def get_zones():
    return MicroSegmentationGateway.get_zone_topology()

@app.get("/api/network/flows")
def get_flows(limit: int = 50, action: Optional[str] = None):
    return MicroSegmentationGateway.get_traffic_flows(limit, action_filter=action)

@app.get("/api/network/nftables")
def get_nftables_status():
    return nft_enforcer.get_status(allowlist_manager.list_rules())

@app.post("/api/network/nftables/sync")
async def sync_nftables_policy():
    res = nft_enforcer.apply_base_policy()
    status = nft_enforcer.get_status(allowlist_manager.list_rules())
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": status})
    return {"sync": res, "status": status}

@app.get("/api/network/allowlist")
def get_allowlist():
    return allowlist_manager.list_rules()

@app.post("/api/network/allowlist")
async def create_or_update_allowlist_rule(rule_data: Dict[str, Any]):
    saved = allowlist_manager.add_or_update_rule(rule_data)
    await ws_manager.broadcast({"type": "ALLOWLIST_UPDATED", "payload": allowlist_manager.list_rules()})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return {"status": "success", "rule": saved}

@app.post("/api/network/allowlist/{rule_id}/toggle")
async def toggle_allowlist_rule(rule_id: str, enabled: Optional[bool] = None):
    rule = allowlist_manager.toggle_rule(rule_id, enabled=enabled)
    if not rule:
        raise HTTPException(status_code=404, detail=f"Allowlist rule '{rule_id}' not found")
    await ws_manager.broadcast({"type": "ALLOWLIST_UPDATED", "payload": allowlist_manager.list_rules()})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return {"status": "success", "rule": rule}

@app.delete("/api/network/allowlist/{rule_id}")
async def delete_allowlist_rule(rule_id: str):
    if not allowlist_manager.delete_rule(rule_id):
        raise HTTPException(status_code=404, detail=f"Allowlist rule '{rule_id}' not found")
    await ws_manager.broadcast({"type": "ALLOWLIST_UPDATED", "payload": allowlist_manager.list_rules()})
    return {"status": "success", "deleted": rule_id}

@app.get("/api/network/matrix")
def get_zone_matrix():
    return allowlist_manager.get_zone_matrix()

@app.post("/api/network/test-lateral-movement")
async def run_lateral_movement_tests():
    report = MicroSegmentationGateway.run_lateral_movement_suite()
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    await ws_manager.broadcast({"type": "STATS_UPDATED", "payload": get_telemetry_metrics()})
    return report

@app.post("/api/network/quarantine")
async def quarantine_network_ip(ip: str = Query(...), reason: str = Query("Manual SecOps Quarantine")):
    siem_detector.quarantined_ips.add(ip)
    res = nft_enforcer.quarantine_ip(ip, reason=reason)
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return {"status": "success", "quarantine": res}

@app.post("/api/network/simulate-flow")
async def simulate_flow(
    source_zone: str = Query("USER_CORPORATE"),
    dest_zone: str = Query("FINANCE_ZONE"),
    port: int = Query(443),
    protocol: str = Query("TCP"),
    has_token: bool = Query(False),
    trust_score: float = Query(0.0),
    user_role: Optional[str] = Query(None),
    source_ip: Optional[str] = Query(None),
    dest_ip: Optional[str] = Query(None),
    username: Optional[str] = Query(None)
):
    resolved_role = user_role or ("ADMIN" if has_token and trust_score >= 90 else "FINANCE" if has_token else None)
    resolved_src_ip = source_ip or ZONE_DEFAULT_IPS.get(source_zone, "10.0.2.77")
    resolved_dst_ip = dest_ip or ZONE_DEFAULT_IPS.get(dest_zone, "10.0.4.10")
    flow = MicroSegmentationGateway.inspect_flow(
        source_zone=source_zone,
        dest_zone=dest_zone,
        source_ip=resolved_src_ip,
        dest_ip=resolved_dst_ip,
        port=port,
        protocol=protocol,
        has_ztna_token=has_token,
        trust_score=trust_score,
        user_role=resolved_role,
        username=username or ("ztna_brokered_user" if has_token else "unauthenticated_probe")
    )
    await ws_manager.broadcast({"type": "TRAFFIC_FLOW", "payload": flow})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return flow

# ----------------- Policy Management ----------------- #
@app.get("/api/policies")
def get_policies():
    return pdp_engine.list_policies()

@app.post("/api/policies")
async def create_or_update_policy(policy_data: Dict[str, Any]):
    pol_id = policy_data.get("id")
    if pol_id and pdp_engine.update_policy(pol_id, policy_data):
        msg = f"Policy {pol_id} updated successfully"
    else:
        pdp_engine.add_policy(policy_data)
        msg = "Policy created successfully"
    await ws_manager.broadcast({"type": "POLICIES_UPDATED", "payload": pdp_engine.list_policies()})
    return {"status": "success", "message": msg}

# ----------------- SIEM & Threat Intelligence ----------------- #
class IncidentStatusRequest(BaseModel):
    status: str
    actor: str = "SecOps"
    notes: str = ""

@app.get("/api/siem/alerts")
def get_alerts(
    limit: int = 50,
    severity: Optional[str] = None,
    threat_type: Optional[str] = None
):
    return siem_detector.get_alerts(limit=limit, severity=severity, threat_type=threat_type)

@app.post("/api/siem/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str):
    alert = siem_detector.acknowledge_alert(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail=f"Alert '{alert_id}' not found")
    return {"status": "success", "alert": alert}

@app.get("/api/siem/incidents")
def get_incidents(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 50
):
    return siem_detector.get_incidents(status=status, severity=severity, limit=limit)

@app.get("/api/siem/incidents/{incident_id}")
def get_incident_detail(incident_id: str):
    inc = siem_detector.get_incident(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found")
    return inc

@app.post("/api/siem/incidents/{incident_id}/status")
async def update_incident_status(incident_id: str, req: IncidentStatusRequest):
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
def get_siem_summary():
    return siem_detector.get_threat_summary()

@app.get("/api/siem/quarantined")
def get_quarantined():
    return siem_detector.get_quarantined_details()

@app.post("/api/siem/clear-quarantine")
async def clear_quarantine(entity: str = Query(...)):
    siem_detector.clear_quarantine(entity)
    nft_enforcer.release_quarantine(entity)
    await ws_manager.broadcast({"type": "QUARANTINE_CLEARED", "payload": entity})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return {"status": "success", "message": f"Quarantine lifted for {entity}"}

# ----------------- Simulated Enterprise Workloads ----------------- #
@app.get("/api/public/announcements")
def get_public_announcements():
    return {"data": services.PUBLIC_ANNOUNCEMENTS}

@app.get("/api/protected/hr/directory")
async def get_hr_directory(context: Dict[str, Any] = Depends(get_current_ztna_context)):
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.HR_EMPLOYEE_DIRECTORY
    }

@app.get("/api/protected/hr/payroll")
async def get_hr_payroll(context: Dict[str, Any] = Depends(get_current_ztna_context)):
    if not context["mfa_verified"]:
        raise HTTPException(status_code=403, detail="Step-Up MFA verification required for payroll records")
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.HR_PAYROLL_RECORDS
    }

@app.get("/api/protected/finance/accounts")
async def get_finance_accounts(context: Dict[str, Any] = Depends(get_current_ztna_context)):
    if context["role"] not in ["FINANCE", "ADMIN"]:
        raise HTTPException(status_code=403, detail="Finance department authorization required")
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.FINANCIAL_ACCOUNTS
    }

@app.post("/api/protected/finance/transfer")
async def dispatch_wire_transfer(
    transfer_data: Dict[str, Any],
    context: Dict[str, Any] = Depends(get_current_ztna_context)
):
    session = context["session"]
    username = context["username"]
    role = context["role"]
    device_id = context["device_id"]
    current_trust = float(session.get("current_trust_score", 0.0))
    session_status = session.get("status", "ACTIVE")

    # 1. Check session state restrictions (e.g. from anomaly detection / impossible travel)
    src_ip = session.get("source_ip", "10.0.2.45")
    if session_status in ["STEP_UP_REQUIRED", "QUARANTINED", "REVOKED"]:
        verdict = "STEP_UP_MFA" if session_status == "STEP_UP_REQUIRED" else "DENY"
        reason = f"Access blocked by ZTNA: Session status is {session_status}. Step-Up verification required."
        enf = MicroSegmentationGateway.enforce_pdp_decision(
            pdp_decision={"decision": verdict, "target_zone": "FINANCE_ZONE", "policy_id": "POL-005", "reason": reason},
            source_zone="USER_CORPORATE",
            source_ip=src_ip,
            username=username,
            role=role,
            trust_score=current_trust,
            port=443,
            session_id=session.get("session_id")
        )
        evt = log_audit_event(
            username=username,
            role=role,
            resource="/api/protected/finance/transfer",
            decision=verdict,
            trust_score=current_trust,
            device_id=device_id,
            reason=reason,
            source_ip=src_ip,
            action="POST"
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        await ws_manager.broadcast({"type": "TRAFFIC_FLOW", "payload": enf["flow"]})
        await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
        raise HTTPException(status_code=403, detail=reason)

    # 2. Check dynamic continuous trust score requirement (Policy POL-005: min_trust 88)
    if current_trust < 88.0:
        reason = f"Access blocked by ZTNA: Dynamic trust score ({current_trust}/100) is below required policy threshold (88/100)."
        enf = MicroSegmentationGateway.enforce_pdp_decision(
            pdp_decision={"decision": "DENY", "target_zone": "FINANCE_ZONE", "policy_id": "POL-005", "reason": reason},
            source_zone="USER_CORPORATE",
            source_ip=src_ip,
            username=username,
            role=role,
            trust_score=current_trust,
            port=443,
            session_id=session.get("session_id")
        )
        evt = log_audit_event(
            username=username,
            role=role,
            resource="/api/protected/finance/transfer",
            decision="DENY",
            trust_score=current_trust,
            device_id=device_id,
            reason=reason,
            source_ip=src_ip,
            action="POST"
        )
        await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
        await ws_manager.broadcast({"type": "TRAFFIC_FLOW", "payload": enf["flow"]})
        await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
        raise HTTPException(status_code=403, detail=reason)

    # 3. Capital disbursement allowed
    enf = MicroSegmentationGateway.enforce_pdp_decision(
        pdp_decision={"decision": "ALLOW", "target_zone": "FINANCE_ZONE", "policy_id": "POL-005"},
        source_zone="USER_CORPORATE",
        source_ip=src_ip,
        username=username,
        role=role,
        trust_score=current_trust,
        port=443,
        session_id=session.get("session_id")
    )
    evt = log_audit_event(
        username=username,
        role=role,
        resource="/api/protected/finance/transfer",
        decision="ALLOW",
        trust_score=current_trust,
        device_id=device_id,
        reason=f"Wire transfer authorized by ZTNA PEP. Posture COMPLIANT, Trust={current_trust} >= 88",
        source_ip=src_ip,
        action="POST"
    )
    await ws_manager.broadcast({"type": "AUDIT_EVENT", "payload": evt})
    await ws_manager.broadcast({"type": "TRAFFIC_FLOW", "payload": enf["flow"]})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    return {
        "status": "DISPATCHED",
        "transfer_id": f"WIRE-{int(time.time())}",
        "authorized_by": username,
        "amount": transfer_data.get("amount", "$150,000.00"),
        "destination": transfer_data.get("destination", "Federal Reserve Wire"),
        "timestamp": time.time()
    }

@app.get("/api/protected/admin/cluster-health")
async def get_admin_nodes(context: Dict[str, Any] = Depends(get_current_ztna_context)):
    if context["role"] != "ADMIN":
        raise HTTPException(status_code=403, detail="Root Administrator clearance required")
    return {
        "access_granted": True,
        "caller": context["username"],
        "data": services.K8S_INFRASTRUCTURE_NODES
    }

# ----------------- Scenario Simulator Endpoints ----------------- #
@app.get("/api/simulator/scenarios")
def list_simulator_scenarios():
    return simulator.list_scenarios()

@app.post("/api/simulator/run/{scenario_id}")
async def run_scenario(scenario_id: str, username: Optional[str] = None):
    try:
        res = simulator.run_scenario(scenario_id, target_username=username)
    except ValueError:
        raise HTTPException(status_code=404, detail="Unknown simulation scenario identifier")

    await ws_manager.broadcast({"type": "SCENARIO_EXECUTED", "payload": res})
    await ws_manager.broadcast({"type": "SESSIONS_UPDATED", "payload": list_active_sessions()})
    await ws_manager.broadcast({"type": "NFTABLES_UPDATED", "payload": nft_enforcer.get_status(allowlist_manager.list_rules())})
    await ws_manager.broadcast({"type": "STATS_UPDATED", "payload": get_telemetry_metrics()})
    return res

# ----------------- Audit Logs & Security Reports ----------------- #
@app.get("/api/audit/logs")
def get_audit_logs(limit: int = 50):
    return AUDIT_LOGS[:limit]

@app.get("/api/reports/nist")
def get_nist_report():
    rules = allowlist_manager.list_rules()
    return ReportGenerator.generate_nist_compliance_report(
        AUDIT_LOGS,
        siem_detector.alerts,
        incidents=siem_detector.get_incidents(limit=200),
        policies=pdp_engine.list_policies(),
        allowlist_rules=rules,
        nftables_status=nft_enforcer.get_status(rules),
        active_sessions=list_active_sessions(),
        quarantined_ips=list(siem_detector.quarantined_ips),
        quarantined_devices=list(siem_detector.quarantined_devices),
        traffic_flows=MicroSegmentationGateway.get_traffic_flows(100),
    )

@app.get("/api/reports/security-summary")
def get_security_summary_report():
    return ReportGenerator.generate_security_summary_report(
        AUDIT_LOGS,
        siem_detector.alerts,
        incidents=siem_detector.get_incidents(limit=200),
        quarantine_details=siem_detector.get_quarantined_details(),
        traffic_flows=MicroSegmentationGateway.get_traffic_flows(100),
    )

@app.get("/api/reports/export/markdown")
def export_markdown_report():
    rules = allowlist_manager.list_rules()
    md = ReportGenerator.generate_markdown_report(
        AUDIT_LOGS,
        siem_detector.alerts,
        incidents=siem_detector.get_incidents(limit=200),
        policies=pdp_engine.list_policies(),
        allowlist_rules=rules,
        nftables_status=nft_enforcer.get_status(rules),
        active_sessions=list_active_sessions(),
        quarantined_ips=list(siem_detector.quarantined_ips),
        quarantined_devices=list(siem_detector.quarantined_devices),
        traffic_flows=MicroSegmentationGateway.get_traffic_flows(100),
    )
    return PlainTextResponse(
        content=md,
        media_type="text/markdown",
        headers={"Content-Disposition": "attachment; filename=ztna_security_report.md"},
    )

@app.get("/api/reports/logs/csv")
def export_csv_logs():
    csv_data = ReportGenerator.generate_csv_logs(AUDIT_LOGS)
    return PlainTextResponse(content=csv_data, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=ztna_audit_logs.csv"})

@app.get("/api/reports/incidents/csv")
def export_incidents_csv():
    csv_data = ReportGenerator.generate_incidents_csv(siem_detector.get_incidents(limit=500))
    return PlainTextResponse(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ztna_incidents.csv"},
    )

def get_telemetry_metrics():
    total = len(AUDIT_LOGS)
    allowed = sum(1 for l in AUDIT_LOGS if l["decision"] == "ALLOW")
    denied = sum(1 for l in AUDIT_LOGS if l["decision"] in ["DENY", "QUARANTINE", "STEP_UP_MFA"])
    avg_trust = round(sum(l["trust_score"] for l in AUDIT_LOGS) / total, 1) if total > 0 else 0.0
    return {
        "total_requests": total,
        "allowed_requests": allowed,
        "blocked_attacks": denied,
        "active_sessions": len(ACTIVE_SESSIONS),
        "avg_trust_score": avg_trust,
        "active_alerts_count": len(siem_detector.alerts),
        "quarantined_count": len(siem_detector.quarantined_ips) + len(siem_detector.quarantined_devices)
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ztna-controller",
        "version": "2.0.0",
        "pdp_engine": "ACTIVE",
        "nftables_mode": nft_enforcer.mode,
        "zones_configured": len(NETWORK_ZONES)
    }

@app.get("/api/telemetry/stats")
def get_stats():
    return get_telemetry_metrics()

@app.on_event("startup")
def on_startup():
    # No pre-seeded data — all telemetry is generated live by real user logins and scenario runs.
    pass
