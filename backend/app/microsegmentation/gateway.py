"""
Software-Defined Micro-Segmentation Gateway and Lateral Movement PEP.
Enforces zero-trust isolation boundaries between enterprise zones.
"""
from typing import Dict, Any, List, Optional
import time
from ..config import NETWORK_ZONES

# Ring-buffer of recent network packet flows
TRAFFIC_FLOW_HISTORY: List[Dict[str, Any]] = []
MAX_FLOW_HISTORY = 100

class MicroSegmentationGateway:
    @staticmethod
    def inspect_flow(
        source_zone: str,
        dest_zone: str,
        source_ip: str,
        dest_ip: str,
        port: int,
        protocol: str = "TCP",
        has_ztna_token: bool = False,
        trust_score: float = 0.0,
        user_role: Optional[str] = None
    ) -> Dict[str, Any]:
        now = time.time()
        
        # Micro-segmentation Rule Matrix:
        # 1. Traffic within same zone: ALLOWED (Subject to endpoint controls)
        # 2. Traffic to DMZ: ALLOWED
        # 3. Direct Workstation -> Finance Zone without high trust ZTNA token: STRICTLY BLOCKED (Lateral Movement)
        # 4. Direct Workstation -> Admin Core without Admin role & high trust: STRICTLY BLOCKED (Lateral Movement)
        
        allowed = False
        decision = "BLOCKED_LATERAL_BREACH"
        reason = "Direct lateral traverse between micro-segments prohibited by Zero Trust policy"
        
        if source_zone == dest_zone:
            allowed = True
            decision = "FORWARDED"
            reason = "Intra-zone permitted traffic"
        elif dest_zone == "DMZ_PUBLIC":
            allowed = True
            decision = "FORWARDED"
            reason = "Egress to DMZ permitted"
        elif has_ztna_token:
            # Check ZTNA Token Trust & Role for destination zone
            if dest_zone == "FINANCE_ZONE":
                if trust_score >= 80 and user_role in ["FINANCE", "ADMIN"]:
                    allowed = True
                    decision = "FORWARDED"
                    reason = "Authenticated ZTNA session routed to Finance Zone"
                else:
                    decision = "BLOCKED_LATERAL_BREACH"
                    reason = f"Lateral traversal blocked: Insufficient trust ({trust_score}<80) or role mismatch"
            elif dest_zone == "ADMIN_CORE":
                if trust_score >= 90 and user_role == "ADMIN":
                    allowed = True
                    decision = "FORWARDED"
                    reason = "Authenticated Admin ZTNA session routed to Core Zone"
                else:
                    decision = "BLOCKED_LATERAL_BREACH"
                    reason = f"Lateral traversal blocked: Admin Core requires Trust >= 90 and ADMIN role"
            elif dest_zone == "HR_ZONE":
                if trust_score >= 60 and user_role in ["HR", "EMPLOYEE", "ADMIN"]:
                    allowed = True
                    decision = "FORWARDED"
                    reason = "Authenticated ZTNA session routed to HR Zone"
                else:
                    decision = "BLOCKED_LATERAL_BREACH"
                    reason = f"Lateral traversal blocked: Insufficient trust for HR Zone"
        else:
            decision = "BLOCKED_LATERAL_BREACH"
            reason = f"Direct unbrokered packet from {source_zone} to {dest_zone} violates micro-segmentation perimeter"

        flow_record = {
            "id": f"flow_{int(now * 1000) % 1000000}",
            "timestamp": now,
            "source_zone": source_zone,
            "source_ip": source_ip,
            "dest_zone": dest_zone,
            "dest_ip": dest_ip,
            "port": port,
            "protocol": protocol,
            "action": decision,
            "allowed": allowed,
            "reason": reason,
            "trust_score": trust_score
        }
        
        TRAFFIC_FLOW_HISTORY.insert(0, flow_record)
        if len(TRAFFIC_FLOW_HISTORY) > MAX_FLOW_HISTORY:
            TRAFFIC_FLOW_HISTORY.pop()
            
        return flow_record

    @staticmethod
    def get_traffic_flows(limit: int = 50) -> List[Dict[str, Any]]:
        return TRAFFIC_FLOW_HISTORY[:limit]

    @staticmethod
    def get_zone_topology() -> Dict[str, Any]:
        return {
            "zones": list(NETWORK_ZONES.values()),
            "total_flows_inspected": len(TRAFFIC_FLOW_HISTORY),
            "blocked_lateral_attempts": sum(1 for f in TRAFFIC_FLOW_HISTORY if not f["allowed"])
        }
