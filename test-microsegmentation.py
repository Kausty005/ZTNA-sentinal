"""
Micro-Segmentation & Network Enforcement Verification Suite:
Validates 5 isolated network zones, default-deny communication, inter-zone allowlisting,
Linux nftables rule generation/counters, permitted & blocked logging, lateral movement
prevention, and Policy Decision Point (PDP) -> nftables enforcement integration.
"""
import base64
import hashlib
import hmac
import os
import struct
import sys
import time
import requests

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_URL = os.getenv("ZTNA_BASE_URL", "http://localhost:8090").rstrip("/")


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


def check(name: str, condition: bool, details: str = ""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] | {name}")
    if details:
        print(f"       -> {details}")
    if not condition:
        sys.exit(1)


def authenticate_user(username: str, password: str, totp_secret: str, device_id: str, source_ip: str) -> dict:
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

    token_data = login_resp.json()["token"]
    access_token = token_data["access_token"]
    session_id = token_data["session_id"]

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
            return {"Authorization": f"Bearer {rotated}", "X-Device-Id": device_id}
        last_err = f"HTTP {mfa_resp.status_code} {mfa_resp.text}"

    raise RuntimeError(f"MFA verification failed for {username}: {last_err}")


def main():
    print("=" * 72)
    print("ZTNA Sentinel - Network Security & Micro-Segmentation Verification")
    print("=" * 72)

    admin_secret = (os.getenv("ZTNA_TEST_ADMIN_TOTP_SECRET") or os.getenv("ZTNA_DEMO_ADMIN_TOTP_SECRET") or "").strip()
    finance_secret = (os.getenv("ZTNA_TEST_FINANCE_TOTP_SECRET") or os.getenv("ZTNA_DEMO_FINANCE_TOTP_SECRET") or "").strip()
    check(
        "0. Session TOTP test secrets provided via environment",
        bool(admin_secret and finance_secret),
        "Required: ZTNA_TEST_ADMIN_TOTP_SECRET and ZTNA_TEST_FINANCE_TOTP_SECRET",
    )

    # 1. Health & Unauthenticated Fail-Closed Checks
    h = requests.get(f"{BASE_URL}/health", timeout=5)
    check("1. GET /health reports healthy controller", h.status_code == 200 and h.json().get("status") == "healthy")

    unauth = requests.get(f"{BASE_URL}/api/network/zones", timeout=5)
    check("2. GET /api/network/zones fails closed (401) without auth", unauth.status_code == 401)

    admin_headers = authenticate_user(
        "alice_admin",
        os.getenv("ZTNA_TEST_ADMIN_PASSWORD", "AdminPass2026!"),
        admin_secret,
        "DEV-CORP-MAC-01",
        "10.0.2.10",
    )
    fin_headers = None

    try:
        # 2. Verify all 5 isolated network zones
        r = requests.get(f"{BASE_URL}/api/network/zones", headers=admin_headers, timeout=5)
        check("3. GET /api/network/zones returns 200 for Step-Up Admin", r.status_code == 200)
        topo = r.json()
        zone_ids = {z["id"] for z in topo["zones"]}
        expected_zones = {"DMZ_PUBLIC", "USER_CORPORATE", "HR_ZONE", "FINANCE_ZONE", "ADMIN_CORE"}
        check("4. All 5 network zones configured", zone_ids == expected_zones, f"Zones: {sorted(zone_ids)}")

        # 3. Verify nftables driver status & default-deny policy
        r = requests.get(f"{BASE_URL}/api/network/nftables", headers=admin_headers, timeout=5)
        check("5. GET /api/network/nftables returns 200", r.status_code == 200)
        nft = r.json()
        check("6. nftables engine reports Default-Deny DROP policy", "DROP" in nft.get("default_policy", ""), f"Mode: {nft.get('mode')}")
        check("7. Live inet ztna_filter ruleset rendered", "table inet ztna_filter" in nft.get("ruleset_preview", ""))

        # 4. Verify 5x5 Inter-Zone Matrix
        r = requests.get(f"{BASE_URL}/api/network/matrix", headers=admin_headers, timeout=5)
        check("8. GET /api/network/matrix returns 200", r.status_code == 200)
        mat = r.json()
        check("9. 5x5 zone matrix covers all 5 zones", set(mat.get("zones", [])) == expected_zones)
        check("10. HR -> FINANCE defaults to DEFAULT_DENY", mat["matrix"]["HR_ZONE"]["FINANCE_ZONE"]["posture"] == "DEFAULT_DENY")

        # 5. Run 8-Vector Automated Lateral Movement Test Suite
        r = requests.post(f"{BASE_URL}/api/network/test-lateral-movement", headers=admin_headers, timeout=10)
        check("11. POST /api/network/test-lateral-movement returns 200", r.status_code == 200)
        suite = r.json()
        check(
            "12. 8-Vector Lateral Movement Prevention Suite passes 100%",
            suite.get("all_passed") is True and suite.get("passed") == 8,
            f"Passed {suite.get('passed')}/{suite.get('total_tests')}",
        )

        # 6. Test Inter-Zone Allowlist CRUD + Toggle
        r = requests.post(
            f"{BASE_URL}/api/network/allowlist",
            headers=admin_headers,
            json={
                "id": "AL-TEST-900",
                "name": "Temp Test HR->Admin Metrics",
                "source_zone": "HR_ZONE",
                "dest_zone": "ADMIN_CORE",
                "protocol": "TCP",
                "ports": [9100],
                "requires_ztna_token": True,
                "min_trust": 85,
                "allowed_roles": ["ADMIN"],
                "enabled": True,
            },
            timeout=5,
        )
        check("13. Create custom inter-zone allowlist rule", r.status_code == 200 and r.json()["rule"]["id"] == "AL-TEST-900")

        r = requests.post(f"{BASE_URL}/api/network/allowlist/AL-TEST-900/toggle", headers=admin_headers, timeout=5)
        check("14. Toggle allowlist rule disabled", r.status_code == 200 and r.json()["rule"]["enabled"] is False)

        r = requests.delete(f"{BASE_URL}/api/network/allowlist/AL-TEST-900", headers=admin_headers, timeout=5)
        check("15. Delete custom allowlist rule", r.status_code == 200 and r.json()["deleted"] == "AL-TEST-900")

        # 7. PDP Integration -> Dynamic nftables Lease + Revocation for bob_finance
        fin_headers = authenticate_user(
            "bob_finance",
            os.getenv("ZTNA_TEST_FINANCE_PASSWORD", "FinancePass2026!"),
            finance_secret,
            "DEV-CORP-WIN-02",
            "10.0.2.45",
        )
        check("16. bob_finance authentication & RFC 6238 Step-Up MFA succeed", True)

        eval_allow = requests.post(
            f"{BASE_URL}/api/access/evaluate",
            headers=fin_headers,
            json={
                "resource": "/api/protected/finance/accounts",
                "action": "GET",
                "source_ip": "10.0.2.45",
                "source_zone": "USER_CORPORATE",
            },
            timeout=5,
        )
        ev_data = eval_allow.json()
        check(
            "17. PDP ALLOW grants nftables ephemeral lease",
            eval_allow.status_code == 200
            and ev_data.get("decision") == "ALLOW"
            and ev_data.get("network_enforcement", {}).get("enforcement_action") == "LEASE_GRANTED"
            and ev_data.get("microsegmentation_flow", {}).get("allowed") is True,
            f"Enforcement: {ev_data.get('network_enforcement', {}).get('enforcement_action')}",
        )

        # Request ADMIN_CORE resource with FINANCE role -> DENY -> Lease Revoked!
        eval_deny = requests.post(
            f"{BASE_URL}/api/access/evaluate",
            headers=fin_headers,
            json={
                "resource": "/api/protected/admin/cluster-health",
                "action": "GET",
                "source_ip": "10.0.2.45",
                "source_zone": "USER_CORPORATE",
            },
            timeout=5,
        )
        deny_data = eval_deny.json()
        check(
            "18. PDP DENY revokes lease & blocks network flow",
            eval_deny.status_code == 200
            and deny_data.get("decision") == "DENY"
            and deny_data.get("network_enforcement", {}).get("enforcement_action") == "LEASE_REVOKED_DEFAULT_DENY"
            and deny_data.get("microsegmentation_flow", {}).get("allowed") is False,
            f"Enforcement: {deny_data.get('network_enforcement', {}).get('enforcement_action')}",
        )

        # 8. Verify both permitted and blocked traffic are logged
        flows_resp = requests.get(f"{BASE_URL}/api/network/flows?limit=100", headers=admin_headers, timeout=5)
        check("19. GET /api/network/flows returns 200", flows_resp.status_code == 200)
        all_flows = flows_resp.json()
        flows_allow = [f for f in all_flows if f.get("allowed") is True]
        flows_block = [f for f in all_flows if f.get("allowed") is False]
        check(
            "20. Both permitted and blocked flows logged in gateway telemetry",
            len(flows_allow) > 0 and len(flows_block) > 0,
            f"Permitted: {len(flows_allow)}, Blocked: {len(flows_block)}",
        )
    finally:
        for hdrs in (admin_headers, fin_headers):
            if hdrs:
                try:
                    requests.post(f"{BASE_URL}/api/auth/logout", headers=hdrs, timeout=5)
                except Exception:
                    pass

    print("=" * 72)
    print("ALL 20 MICRO-SEGMENTATION & ENFORCEMENT VERIFICATION CHECKS PASSED!")
    print("=" * 72)


if __name__ == "__main__":
    main()
