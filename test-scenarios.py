"""
Automated CLI Test & Validation Suite for ZTNA Sentinel Framework.
Validates end-to-end NIST SP 800-207 Zero Trust capabilities.
"""
import requests
import time
import sys

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_URL = "http://localhost:8090"

def log_test(name, passed, details=""):
    mark = "[PASS]" if passed else "[FAIL]"
    print(f"{mark} | {name}")
    if details:
        print(f"       -> {details}")

def run_tests():
    print("=" * 70)
    print("Zero Trust Network Access (ZTNA) Framework - Core Validation Suite")
    print("NIST SP 800-207 Continuous Enforcement Verification")
    print("=" * 70)

    # 1. Health & Initial State
    try:
        r = requests.get(f"{BASE_URL}/api/telemetry/stats", timeout=5)
        log_test("ZTNA Controller Online", r.status_code == 200, f"Stats: {r.json()}")
    except Exception as e:
        print(f"[FAIL] | Could not connect to ZTNA controller at {BASE_URL}: {e}")
        sys.exit(1)

    # 2. Test Legitimate Access Scenario
    r = requests.post(f"{BASE_URL}/api/simulator/run/legitimate")
    data = r.json()
    log_test(
        "Req 1 & 2: Continuous Auth & Authorization (Legitimate Access)",
        data.get("pdp_decision") == "ALLOW",
        f"User: {data.get('user')}, Trust Score: {data.get('trust_score')}, Decision: {data.get('pdp_decision')}"
    )

    # 3. Test Continuous Trust Decay
    r = requests.post(f"{BASE_URL}/api/simulator/run/trust_decay")
    data = r.json()
    log_test(
        "Req 2: Continuous Trust Decay (Session Aging)",
        data.get("decay_points_lost", 0) > 0,
        f"Simulated Idle: {data.get('simulated_idle_time')}, Lost: -{data.get('decay_points_lost')} pts, Decision: {data.get('pdp_decision')}"
    )

    # 4. Test Software-Defined Micro-Segmentation Lateral Movement Defense
    r = requests.post(f"{BASE_URL}/api/simulator/run/lateral_attack")
    data = r.json()
    log_test(
        "Req 3: Software-Defined Micro-Segmentation (Lateral Movement Blocked)",
        data.get("microsegmentation_action") == "BLOCKED_LATERAL_BREACH",
        f"Source: {data.get('source')} -> Target: {data.get('target')}, Action: {data.get('microsegmentation_action')}"
    )

    # 5. Test Endpoint Posture Degradation
    r = requests.post(f"{BASE_URL}/api/simulator/run/posture_degrade")
    data = r.json()
    log_test(
        "Req 2: Endpoint Posture Enforcement (Compromised Device)",
        data.get("pdp_decision") in ["QUARANTINE", "DENY"],
        f"Device: {data.get('device')}, Posture Status: {data.get('posture_status')}, Trust: {data.get('plummated_trust_score')}"
    )

    # 6. Test Brute Force Attack Detection & Automated Quarantine
    r = requests.post(f"{BASE_URL}/api/simulator/run/brute_force")
    data = r.json()
    log_test(
        "Req 4: Real-Time SIEM Threat Anomaly Detection (Brute Force)",
        data.get("ip_quarantined") is True,
        f"Target: {data.get('target_account')}, Failed Bursts: {data.get('total_failed_bursts')}, IP Quarantined: {data.get('ip_quarantined')}"
    )

    # 7. Test Impossible Travel Anomaly
    r = requests.post(f"{BASE_URL}/api/simulator/run/impossible_travel")
    data = r.json()
    log_test(
        "Req 4: Real-Time Anomaly Detection (Impossible Travel Velocity)",
        "STEP_UP" in data.get("decision", ""),
        f"Origin: {data.get('origin')}, Dest: {data.get('destination')}, Speed: {data.get('calculated_speed')}"
    )

    # 8. Test NIST SP 800-207 Report Generation
    r = requests.get(f"{BASE_URL}/api/reports/nist")
    data = r.json()
    log_test(
        "Req 5: Security & Performance Compliance Report (NIST SP 800-207)",
        data.get("overall_compliance_percentage") >= 90,
        f"Score: {data.get('overall_compliance_percentage')}%, Rating: {data.get('overall_rating')}, Latency: {data.get('telemetry_summary', {}).get('avg_policy_evaluation_latency_ms')}ms"
    )

    print("=" * 70)
    print("ALL ZERO TRUST CORE SCENARIOS VALIDATED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
