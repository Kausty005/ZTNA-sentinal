"""
Device Posture Assessment Engine for Zero Trust.
Evaluates endpoint hygiene, security telemetry, MDM enrollment, and compliance.
"""
from typing import Dict, Any, List
from pydantic import BaseModel, Field

class DeviceTelemetry(BaseModel):
    device_id: str
    os_type: str = "Windows"             # Windows, macOS, Linux, iOS, Android, Unknown
    os_version: str = "11.0.22631"
    disk_encrypted: bool = True
    antivirus_active: bool = True
    firewall_active: bool = True
    jailbroken_or_rooted: bool = False
    mdm_enrolled: bool = True
    client_cert_valid: bool = True
    patch_level_days_old: int = 12

class PostureEvaluationResult(BaseModel):
    device_id: str
    posture_score: float                # 0 to 100
    is_compliant: bool
    status: str                         # COMPLIANT, NON_COMPLIANT, QUARANTINED
    findings: List[str]
    breakdown: Dict[str, float]

# Known corporate managed devices registry
MANAGED_DEVICE_INVENTORY: Dict[str, Dict[str, Any]] = {
    "DEV-CORP-MAC-01": {"owner": "alice_admin", "model": "MacBook Pro M3", "registered": True},
    "DEV-CORP-WIN-02": {"owner": "bob_finance", "model": "ThinkPad X1 Carbon", "registered": True},
    "DEV-CORP-WIN-03": {"owner": "carol_hr", "model": "Dell Latitude 7440", "registered": True},
    "DEV-CORP-LINUX-04": {"owner": "dave_dev", "model": "Lenovo P16 Gen 2", "registered": True},
    "DEV-ROGUE-UNMANAGED": {"owner": "unknown", "model": "Generic VM / Kali", "registered": False}
}

class PostureEvaluator:
    @staticmethod
    def evaluate(telemetry: DeviceTelemetry) -> PostureEvaluationResult:
        score = 100.0
        findings = []
        breakdown = {
            "os_hygiene": 20.0,
            "encryption": 20.0,
            "edr_firewall": 30.0,
            "mdm_inventory": 20.0,
            "patch_status": 10.0
        }
        
        # 1. Critical Disqualifiers
        if telemetry.jailbroken_or_rooted:
            score -= 60.0
            breakdown["os_hygiene"] = 0.0
            findings.append("CRITICAL: Jailbroken / Rooted OS environment detected")
        
        # 2. Antivirus & EDR
        if not telemetry.antivirus_active:
            score -= 30.0
            breakdown["edr_firewall"] -= 20.0
            findings.append("HIGH: Antivirus / Endpoint Detection & Response (EDR) agent is INACTIVE")
            
        if not telemetry.firewall_active:
            score -= 15.0
            breakdown["edr_firewall"] -= 10.0
            findings.append("MEDIUM: Host personal firewall is DISABLED")

        # 3. Disk Encryption
        if not telemetry.disk_encrypted:
            score -= 25.0
            breakdown["encryption"] = 0.0
            findings.append("HIGH: Full disk encryption (BitLocker/FileVault) is DISABLED")

        # 4. MDM Enrollment & Inventory
        if not telemetry.mdm_enrolled:
            score -= 15.0
            breakdown["mdm_inventory"] -= 10.0
            findings.append("MEDIUM: Device not enrolled in Enterprise MDM (Intune/Jamf)")

        is_registered = telemetry.device_id in MANAGED_DEVICE_INVENTORY and MANAGED_DEVICE_INVENTORY[telemetry.device_id]["registered"]
        if not is_registered:
            score -= 20.0
            breakdown["mdm_inventory"] -= 10.0
            findings.append("HIGH: Unrecognized / Unregistered Device Hardware Identifier")

        # 5. Client Certificate
        if not telemetry.client_cert_valid:
            score -= 20.0
            findings.append("HIGH: Client PKI / TPM mutual TLS certificate invalid or missing")

        # 6. Patch Status
        if telemetry.patch_level_days_old > 30:
            penalty = min(10.0, (telemetry.patch_level_days_old - 30) * 0.5)
            score -= penalty
            breakdown["patch_status"] = max(0.0, 10.0 - penalty)
            findings.append(f"LOW: OS patch level is {telemetry.patch_level_days_old} days old (>30 threshold)")

        final_score = max(0.0, min(100.0, round(score, 1)))
        
        if final_score < 40 or telemetry.jailbroken_or_rooted:
            status = "QUARANTINED"
            is_compliant = False
        elif final_score < 70:
            status = "NON_COMPLIANT"
            is_compliant = False
        else:
            status = "COMPLIANT"
            is_compliant = True

        if not findings:
            findings.append("Endpoint complies with all enterprise zero-trust posture checks")

        return PostureEvaluationResult(
            device_id=telemetry.device_id,
            posture_score=final_score,
            is_compliant=is_compliant,
            status=status,
            findings=findings,
            breakdown=breakdown
        )
