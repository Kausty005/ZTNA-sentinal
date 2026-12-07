"""
Continuous Verification and Dynamic Trust Scoring Engine.
Re-evaluates trust on every request with time-decay and contextual risk metrics.
"""
from typing import Dict, Any, List, Optional
import time
import math
from ..config import SESSION_DECAY_RATE_PER_MINUTE
from ..posture.evaluator import PostureEvaluationResult

class TrustEvaluationContext:
    def __init__(
        self,
        username: str,
        role: str,
        mfa_verified: bool,
        posture_result: PostureEvaluationResult,
        source_ip: str,
        source_country: str = "US",
        request_path: str = "/",
        session_created_at: Optional[float] = None,
        last_mfa_at: Optional[float] = None,
        anomalies_detected: Optional[List[str]] = None,
        is_vpn: bool = True
    ):
        self.username = username
        self.role = role
        self.mfa_verified = mfa_verified
        self.posture_result = posture_result
        self.source_ip = source_ip
        self.source_country = source_country
        self.request_path = request_path
        self.session_created_at = session_created_at or time.time()
        self.last_mfa_at = last_mfa_at or (self.session_created_at if mfa_verified else 0)
        self.anomalies_detected = anomalies_detected or []
        self.is_vpn = is_vpn

class TrustEngine:
    @staticmethod
    def calculate_trust_score(ctx: TrustEvaluationContext) -> Dict[str, Any]:
        now = time.time()
        
        # 1. Identity & Auth Component (Max 25 pts)
        auth_score = 15.0
        if ctx.mfa_verified:
            auth_score += 10.0
            
        # 2. Device Posture Component (Max 35 pts)
        # Scaled from posture_result.posture_score (0-100)
        posture_score = (ctx.posture_result.posture_score / 100.0) * 35.0
        
        # 3. Network & Location Component (Max 20 pts)
        network_score = 20.0
        if ctx.source_ip.startswith("192.168.") or ctx.source_ip.startswith("10.") or ctx.source_ip == "127.0.0.1" or ctx.source_ip == "::1":
            network_score = 20.0
        elif ctx.is_vpn:
            network_score = 16.0
        else:
            network_score = 8.0  # External unverified IP
            
        # 4. Behavioral & Context Component (Max 20 pts)
        behavior_score = 20.0
        # Time of day risk (mock simulation)
        hour = time.localtime(now).tm_hour
        if hour < 6 or hour > 23:
            behavior_score -= 3.0  # Off-hours access penalty
            
        # 5. Continuous Trust Decay Penalty
        # For every minute session has aged without re-auth, apply decay
        session_age_minutes = max(0.0, (now - ctx.session_created_at) / 60.0)
        decay_penalty = min(30.0, session_age_minutes * SESSION_DECAY_RATE_PER_MINUTE)
        
        # 6. Active Anomaly Penalties
        anomaly_penalty = 0.0
        for anomaly in ctx.anomalies_detected:
            if "BRUTE_FORCE" in anomaly:
                anomaly_penalty += 40.0
            elif "IMPOSSIBLE_TRAVEL" in anomaly:
                anomaly_penalty += 50.0
            elif "LATERAL_MOVEMENT" in anomaly:
                anomaly_penalty += 60.0
            elif "POSTURE_TAMPER" in anomaly:
                anomaly_penalty += 35.0
            else:
                anomaly_penalty += 20.0

        # Calculate final raw and clamped trust score
        raw_score = (auth_score + posture_score + network_score + behavior_score) - decay_penalty - anomaly_penalty
        final_score = max(0.0, min(100.0, round(raw_score, 1)))
        
        # Determine Trust Category
        if final_score >= 85:
            category = "VERY_HIGH"
            badge = "Trusted Executive / SecOps"
        elif final_score >= 70:
            category = "HIGH"
            badge = "Standard Compliant Corporate"
        elif final_score >= 50:
            category = "MEDIUM"
            badge = "Degraded / Step-Up Required"
        elif final_score >= 30:
            category = "LOW"
            badge = "Suspicious / Restricted"
        else:
            category = "CRITICAL"
            badge = "Untrusted / Quarantine Candidate"

        return {
            "trust_score": final_score,
            "category": category,
            "badge": badge,
            "session_age_minutes": round(session_age_minutes, 1),
            "decay_penalty": round(decay_penalty, 1),
            "anomaly_penalty": round(anomaly_penalty, 1),
            "breakdown": {
                "auth_factor": round(auth_score, 1),
                "posture_factor": round(posture_score, 1),
                "network_factor": round(network_score, 1),
                "behavior_factor": round(behavior_score, 1),
                "decay_subtraction": round(-decay_penalty, 1),
                "anomaly_subtraction": round(-anomaly_penalty, 1)
            }
        }
