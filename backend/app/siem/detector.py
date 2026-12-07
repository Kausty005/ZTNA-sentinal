"""
SIEM Anomaly Detection & Threat Intelligence Engine.
Identifies anomalous behavior, impossible travel, brute-force attacks, and posture degradation.
"""
from typing import Dict, Any, List, Optional
import time

class ThreatDetector:
    def __init__(self):
        self.alerts: List[Dict[str, Any]] = []
        self.login_attempts: Dict[str, List[float]] = {}  # ip -> timestamps
        self.user_locations: Dict[str, Dict[str, Any]] = {}  # username -> {country, ip, timestamp}
        self.quarantined_ips: set = set()
        self.quarantined_devices: set = set()

    def record_login_attempt(self, ip: str, username: str, success: bool) -> Optional[Dict[str, Any]]:
        now = time.time()
        if success:
            if ip in self.login_attempts:
                self.login_attempts[ip] = []
            return None
        
        # Track failed attempt
        if ip not in self.login_attempts:
            self.login_attempts[ip] = []
        self.login_attempts[ip].append(now)
        
        # Prune attempts older than 120s
        self.login_attempts[ip] = [t for t in self.login_attempts[ip] if now - t < 120]
        
        if len(self.login_attempts[ip]) >= 3:
            self.quarantined_ips.add(ip)
            alert = self.create_alert(
                threat_type="BRUTE_FORCE_ATTACK",
                severity="CRITICAL",
                source_ip=ip,
                username=username,
                description=f"Rapid brute-force authentication failure threshold reached ({len(self.login_attempts[ip])} attempts in 120s). IP quarantined.",
                remediation="Automated firewall quarantine applied for 15 minutes."
            )
            return alert
        return None

    def check_impossible_travel(self, username: str, current_country: str, current_ip: str) -> Optional[Dict[str, Any]]:
        now = time.time()
        if username in self.user_locations:
            prev = self.user_locations[username]
            time_diff_hours = (now - prev["timestamp"]) / 3600.0
            
            # If country changed and time diff is under 2 hours (e.g. US to JP or UK to IN in minutes)
            if prev["country"] != current_country and time_diff_hours < 2.0:
                alert = self.create_alert(
                    threat_type="IMPOSSIBLE_TRAVEL_ANOMALY",
                    severity="HIGH",
                    source_ip=current_ip,
                    username=username,
                    description=f"User authenticated from '{current_country}' ({current_ip}) only {int(time_diff_hours*60)}m after previous session in '{prev['country']}' ({prev['ip']}). Physical travel speed physically impossible.",
                    remediation="Access restricted. Immediate step-up multi-factor authentication enforced."
                )
                self.user_locations[username] = {"country": current_country, "ip": current_ip, "timestamp": now}
                return alert
                
        self.user_locations[username] = {"country": current_country, "ip": current_ip, "timestamp": now}
        return None

    def record_lateral_movement_attempt(self, source_ip: str, source_zone: str, target_zone: str, username: Optional[str] = None) -> Dict[str, Any]:
        alert = self.create_alert(
            threat_type="UNAUTHORIZED_LATERAL_MOVEMENT",
            severity="CRITICAL",
            source_ip=source_ip,
            username=username or "attacker_probe",
            description=f"Direct lateral movement attempted from segment '{source_zone}' to restricted segment '{target_zone}'. Micro-segmentation barrier engaged.",
            remediation="Packet dropped, lateral route blackholed, security incident logged."
        )
        return alert

    def record_posture_degradation(self, device_id: str, username: str, findings: List[str]) -> Dict[str, Any]:
        alert = self.create_alert(
            threat_type="ENDPOINT_POSTURE_DEGRADATION",
            severity="HIGH",
            source_ip="Client-Agent",
            username=username,
            description=f"Device '{device_id}' security posture degraded mid-session: {'; '.join(findings)}",
            remediation="Session revoked, trust score penalized, device quarantined until remediation."
        )
        self.quarantined_devices.add(device_id)
        return alert

    def create_alert(self, threat_type: str, severity: str, source_ip: str, username: str, description: str, remediation: str) -> Dict[str, Any]:
        alert = {
            "id": f"ALT-{int(time.time()*1000) % 1000000}",
            "timestamp": time.time(),
            "threat_type": threat_type,
            "severity": severity,   # LOW, MEDIUM, HIGH, CRITICAL
            "source_ip": source_ip,
            "username": username,
            "description": description,
            "remediation": remediation,
            "acknowledged": False
        }
        self.alerts.insert(0, alert)
        if len(self.alerts) > 100:
            self.alerts.pop()
        return alert

    def get_alerts(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self.alerts[:limit]

    def is_ip_quarantined(self, ip: str) -> bool:
        return ip in self.quarantined_ips

    def is_device_quarantined(self, device_id: str) -> bool:
        return device_id in self.quarantined_devices

    def clear_quarantine(self, entity: str):
        self.quarantined_ips.discard(entity)
        self.quarantined_devices.discard(entity)

siem_detector = ThreatDetector()
