"""
Automated CLI Test & Validation Suite for ZTNA Sentinel Framework.
Validates end-to-end NIST SP 800-207 Zero Trust capabilities against a live controller.
"""
import base64
import hashlib
import hmac
import os
import struct
import sys
import time
import requests

# Ensure UTF-8 output on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_URL = os.getenv("ZTNA_BASE_URL", "http://localhost:8090").rstrip("/")
FAILURES = 0


def _generate_totp(secret_b32: str, step_offset: int = 0) -> str:
    padded = secret_b32.strip().upper()
    padded += "=" * (-len(padded) % 8)
    key = base64.b32decode(padded, casefold=False)
    step = int(time.time() // 30) + step_offset
    msg = struct.pack(">Q", step)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return f"{code % 1_000_000:06d}"


def log_test(name: str, passed: bool, details: str = ""):
    global FAILURES
    mark = "[PASS]" if passed else "[FAIL]"
    print(f"{mark} | {name}")
    if details:
        print(f"       -> {details}")
    if not passed:
        FAILURES += 1


def authenticate_session(username: str, password: str, totp_secret: str, device_id: str, source_ip: str) -> dict:
    login_resp = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "username": username,
            "password": password,
            "source_ip": source_ip,
            "country": "United States",
            "device_telemetry": {
                "device_id": device_id,
                "os_type": "macOS" if "MAC" in device_id else "Windows",
                "disk_encrypted": True,
                "antivirus_active": True,
                "firewall_active": True,
                "jailbroken_or_rooted": False,
            },
        },
        timeout=5,
    )
    if login_resp.status_code != 200:
        raise RuntimeError(f"Login failed for {username}: HTTP {login_resp.status_code} {login_resp.text}")

    payload = login_resp.json()
    token_data = payload["token"]
    access_token = token_data["access_token"]
    session_id = token_data["session_id"]

    # Complete RFC 6238 Step-Up MFA (tries valid window offsets cleanly without disabling replay protection)
    last_err = None
    for offset in (-1, 0, 1):
        code = _generate_totp(totp_secret, step_offset=offset)
        mfa_resp = requests.post(
            f"{BASE_URL}/api/auth/mfa/verify",
            headers={"Authorization": f"Bearer {access_token}", "X-Device-Id": device_id},
            json={"username": username, "mfa_code": code, "session_id": session_id},
            timeout=5,
        )
        if mfa_resp.status_code == 200:
            rotated = mfa_resp.json().get("access_token", access_token)
            return {
                "headers": {"Authorization": f"Bearer {rotated}", "X-Device-Id": device_id},
                "session_id": session_id,
            }
        last_err = f"HTTP {mfa_resp.status_code} {mfa_resp.text}"

    raise RuntimeError(f"MFA verification failed for {username}: {last_err}")


def run_tests():
    print("=" * 70)
    print("Zero Trust Network Access (ZTNA) Framework - Core Validation Suite")
    print("NIST SP 800-207 Continuous Enforcement Verification")
    print("=" * 70)

    admin_secret = (os.getenv("ZTNA_TEST_ADMIN_TOTP_SECRET") or os.getenv("ZTNA_DEMO_ADMIN_TOTP_SECRET") or "").strip()
    if not admin_secret:
        print("[FAIL] | ZTNA_TEST_ADMIN_TOTP_SECRET (or ZTNA_DEMO_ADMIN_TOTP_SECRET) is required for authenticated runs.")
        sys.exit(1)

    # 1. Health check + fail-closed unauthenticated check
    try:
        health = requests.get(f"{BASE_URL}/health", timeout=5)
        log_test("ZTNA Controller Health Check", health.status_code == 200 and health.json().get("status") == "healthy", f"Status: {health.status_code}")
        unauth = requests.get(f"{BASE_URL}/api/telemetry/stats", timeout=5)
        log_test("Zero Trust Fail-Closed Telemetry (401 without JWT)", unauth.status_code == 401, f"HTTP {unauth.status_code}")
    except Exception as e:
        print(f"[FAIL] | Could not connect to ZTNA controller at {BASE_URL}: {e}")
        sys.exit(1)

    # Authenticate SOC Admin with JWT + TOTP MFA + Device Binding
    try:
        admin_auth = authenticate_session(
            username="alice_admin",
            password=os.getenv("ZTNA_TEST_ADMIN_PASSWORD", "AdminPass2026!"),
            totp_secret=admin_secret,
            device_id="DEV-CORP-MAC-01",
            source_ip="10.0.2.10",
        )
        headers = admin_auth["headers"]
        log_test("Admin Authentication & Step-Up TOTP MFA", True, "alice_admin session ACTIVE with rotated JWT")
    except Exception as e:
        log_test("Admin Authentication & Step-Up TOTP MFA", False, str(e))
        sys.exit(1)

    try:
        stats_res = requests.get(f"{BASE_URL}/api/telemetry/stats", headers=headers, timeout=5)
        log_test("Authenticated Telemetry Stats Access", stats_res.status_code == 200, f"Stats: {stats_res.json()}")

        # 2. Legitimate Access Scenario (defaults to bob_finance -> FINANCE_ZONE)
        r = requests.post(f"{BASE_URL}/api/simulator/run/legitimate", headers=headers, timeout=5)
        data = r.json()
        log_test(
            "Req 1 & 2: Continuous Auth & Authorization (Legitimate Access)",
            r.status_code == 200 and data.get("pdp_decision") == "ALLOW",
            f"User: {data.get('user')}, Trust Score: {data.get('trust_score')}, Decision: {data.get('pdp_decision')}",
        )

        # 3. Continuous Trust Decay
        r = requests.post(f"{BASE_URL}/api/simulator/run/trust_decay", headers=headers, timeout=5)
        data = r.json()
        log_test(
            "Req 2: Continuous Trust Decay (Session Aging)",
            r.status_code == 200 and data.get("decay_points_lost", 0) > 0,
            f"Simulated Idle: {data.get('simulated_idle_time')}, Lost: -{data.get('decay_points_lost')} pts, Decision: {data.get('pdp_decision')}",
        )

        # 4. Software-Defined Micro-Segmentation Lateral Movement Defense
        r = requests.post(f"{BASE_URL}/api/simulator/run/lateral_attack", headers=headers, timeout=5)
        data = r.json()
        log_test(
            "Req 3: Software-Defined Micro-Segmentation (Lateral Movement Blocked)",
            r.status_code == 200 and data.get("microsegmentation_action") == "BLOCKED_LATERAL_BREACH",
            f"Source: {data.get('source')} -> Target: {data.get('target')}, Action: {data.get('microsegmentation_action')}",
        )

        # 5. Endpoint Posture Degradation
        r = requests.post(f"{BASE_URL}/api/simulator/run/posture_degrade?username=carol_hr", headers=headers, timeout=5)
        data = r.json()
        log_test(
            "Req 2: Endpoint Posture Enforcement (Compromised Device)",
            r.status_code == 200 and data.get("pdp_decision") in ["QUARANTINE", "DENY"],
            f"Device: {data.get('device')}, Posture Status: {data.get('posture_status')}, Trust: {data.get('plummated_trust_score')}",
        )

        # 6. Brute Force Attack Detection & Automated Quarantine
        r = requests.post(f"{BASE_URL}/api/simulator/run/brute_force?username=carol_hr", headers=headers, timeout=5)
        data = r.json()
        log_test(
            "Req 4: Real-Time SIEM Threat Anomaly Detection (Brute Force)",
            r.status_code == 200 and data.get("ip_quarantined") is True,
            f"Target: {data.get('target_account')}, Failed Bursts: {data.get('total_failed_bursts')}, IP Quarantined: {data.get('ip_quarantined')}",
        )

        # 7. Impossible Travel Anomaly
        r = requests.post(f"{BASE_URL}/api/simulator/run/impossible_travel?username=dave_dev", headers=headers, timeout=5)
        data = r.json()
        log_test(
            "Req 4: Real-Time Anomaly Detection (Impossible Travel Velocity)",
            r.status_code == 200 and "STEP_UP" in data.get("decision", ""),
            f"Origin: {data.get('origin')}, Dest: {data.get('destination')}, Speed: {data.get('calculated_speed')}",
        )

        # 8. Extended UEBA, Enumeration, Correlated APT Chain & Password Spraying (Scenarios 7-10)
        for sid, label, key, check_fn in [
            ("behavioral_anomaly", "Scenario 7: UEBA Behavioral Anomaly", "pdp_decision", lambda v: v == "DENY"),
            ("suspicious_access", "Scenario 8: Suspicious Endpoint Enumeration", "alerts_triggered", lambda v: "ENDPOINT_ENUMERATION" in (v or [])),
            ("coordinated_attack", "Scenario 9: Multi-Stage APT Kill Chain", "escalated_severity", lambda v: v == "CRITICAL"),
            ("password_spray", "Scenario 10: Distributed Password Spraying", "ip_quarantined", lambda v: v is True),
        ]:
            sr = requests.post(f"{BASE_URL}/api/simulator/run/{sid}", headers=headers, timeout=5)
            sd = sr.json()
            log_test(label, sr.status_code == 200 and check_fn(sd.get(key)), f"Result: {sd.get(key)}")

        # 9. NIST SP 800-207 Report Generation
        r = requests.get(f"{BASE_URL}/api/reports/nist", headers=headers, timeout=5)
        data = r.json()
        log_test(
            "Req 5: Security & Performance Compliance Report (NIST SP 800-207)",
            r.status_code == 200 and data.get("overall_compliance_percentage", 0) >= 90,
            f"Score: {data.get('overall_compliance_percentage')}%, Rating: {data.get('overall_rating')}, Latency: {data.get('telemetry_summary', {}).get('avg_policy_evaluation_latency_ms')}ms",
        )
    finally:
        try:
            requests.post(f"{BASE_URL}/api/auth/logout", headers=headers, timeout=5)
        except Exception:
            pass

    print("=" * 70)
    if FAILURES > 0:
        print(f"VALIDATION FAILED: {FAILURES} check(s) failed.")
        sys.exit(1)
    print("ALL ZERO TRUST CORE SCENARIOS VALIDATED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    run_tests()
