"""
Member 2 Automated Verification Suite:
Validates 5 isolated network zones, default-deny communication, inter-zone allowlisting,
Linux nftables rule generation/counters, permitted & blocked logging, lateral movement
prevention, and Member 1 PDP decision -> Member 2 network enforcement integration.
"""
import sys
import requests

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_URL = "http://localhost:8090"


def check(name: str, condition: bool, details: str = ""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] | {name}")
    if details:
        print(f"       -> {details}")
    if not condition:
        sys.exit(1)


def main():
    print("=" * 72)
    print("ZTNA Sentinel - Member 2 Network Security & Micro-Segmentation Suite")
    print("=" * 72)

    # 1. Verify all 5 isolated network zones
    r = requests.get(f"{BASE_URL}/api/network/zones", timeout=5)
    check("1. GET /api/network/zones returns 200", r.status_code == 200)
    topo = r.json()
    zone_ids = {z["id"] for z in topo["zones"]}
    expected_zones = {"DMZ_PUBLIC", "USER_CORPORATE", "HR_ZONE", "FINANCE_ZONE", "ADMIN_CORE"}
    check("2. All 5 network zones configured", zone_ids == expected_zones, f"Zones: {sorted(zone_ids)}")

    # 2. Verify nftables driver status & default-deny policy
    r = requests.get(f"{BASE_URL}/api/network/nftables", timeout=5)
    nft = r.json()
    check("3. nftables engine reports Default-Deny DROP policy", "DROP" in nft.get("default_policy", ""), f"Mode: {nft.get('mode')}")
    check("4. Live inet ztna_filter ruleset rendered", "table inet ztna_filter" in nft.get("ruleset_preview", ""))

    # 3. Verify 5x5 Inter-Zone Matrix
    r = requests.get(f"{BASE_URL}/api/network/matrix", timeout=5)
    mat = r.json()
    check("5. 5x5 zone matrix covers all 5 zones", set(mat.get("zones", [])) == expected_zones)
    check("6. HR -> FINANCE defaults to DEFAULT_DENY", mat["matrix"]["HR_ZONE"]["FINANCE_ZONE"]["posture"] == "DEFAULT_DENY")

    # 4. Run 8-Vector Automated Lateral Movement Test Suite
    r = requests.post(f"{BASE_URL}/api/network/test-lateral-movement", timeout=10)
    suite = r.json()
    check(
        "7. 8-Vector Lateral Movement Prevention Suite passes 100%",
        suite.get("all_passed") is True and suite.get("passed") == 8,
        f"Passed {suite.get('passed')}/{suite.get('total_tests')}"
    )

    # 5. Test Inter-Zone Allowlist CRUD + Toggle
    r = requests.post(
        f"{BASE_URL}/api/network/allowlist",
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
    check("8. Create custom inter-zone allowlist rule", r.status_code == 200 and r.json()["rule"]["id"] == "AL-TEST-900")

    r = requests.post(f"{BASE_URL}/api/network/allowlist/AL-TEST-900/toggle", timeout=5)
    check("9. Toggle allowlist rule disabled", r.status_code == 200 and r.json()["rule"]["enabled"] is False)

    r = requests.delete(f"{BASE_URL}/api/network/allowlist/AL-TEST-900", timeout=5)
    check("10. Delete custom allowlist rule", r.status_code == 200 and r.json()["deleted"] == "AL-TEST-900")

    # 6. Member 1 PDP Integration -> Member 2 Dynamic nftables Lease + Revocation
    login_resp = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={
            "username": "bob_finance",
            "password": "FinancePass2026!",
            "source_ip": "10.0.2.45",
            "country": "United States",
        },
        timeout=5,
    )
    check("11. Member 1 login for bob_finance succeeds", login_resp.status_code == 200)
    token_data = login_resp.json()["token"]
    access_token = token_data["access_token"]
    session_id = token_data["session_id"]

    # Complete MFA so Member 1 PDP returns ALLOW for Finance Accounts
    mfa_resp = requests.post(
        f"{BASE_URL}/api/auth/mfa/verify",
        json={"username": "bob_finance", "mfa_code": "123456", "session_id": session_id},
        timeout=5,
    )
    check("12. Member 1 Step-Up MFA succeeds", mfa_resp.status_code == 200)

    eval_allow = requests.post(
        f"{BASE_URL}/api/access/evaluate",
        headers={"Authorization": f"Bearer {access_token}"},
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
        "13. Member 1 PDP ALLOW grants Member 2 nftables dynamic lease",
        ev_data.get("decision") == "ALLOW"
        and ev_data.get("network_enforcement", {}).get("enforcement_action") == "LEASE_GRANTED"
        and ev_data.get("microsegmentation_flow", {}).get("allowed") is True,
        f"Enforcement: {ev_data.get('network_enforcement', {}).get('enforcement_action')}",
    )

    # Now ask Member 1 PDP for ADMIN_CORE resource with FINANCE role -> DENY -> Lease Revoked!
    eval_deny = requests.post(
        f"{BASE_URL}/api/access/evaluate",
        headers={"Authorization": f"Bearer {access_token}"},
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
        "14. Member 1 PDP DENY revokes lease & blocks network flow",
        deny_data.get("decision") == "DENY"
        and deny_data.get("network_enforcement", {}).get("enforcement_action") == "LEASE_REVOKED_DEFAULT_DENY"
        and deny_data.get("microsegmentation_flow", {}).get("allowed") is False,
        f"Enforcement: {deny_data.get('network_enforcement', {}).get('enforcement_action')}",
    )

    # 7. Verify both permitted and blocked traffic are logged
    flows_allow = requests.get(f"{BASE_URL}/api/network/flows?action=ALLOW&limit=20", timeout=5).json()
    flows_block = requests.get(f"{BASE_URL}/api/network/flows?action=BLOCK&limit=20", timeout=5).json()
    check(
        "15. Both permitted and blocked flows logged in gateway telemetry",
        len(flows_allow) > 0 and len(flows_block) > 0,
        f"Permitted: {len(flows_allow)}, Blocked: {len(flows_block)}",
    )

    print("=" * 72)
    print("ALL 15 MEMBER 2 NETWORK SECURITY & MICRO-SEGMENTATION CHECKS PASSED!")
    print("=" * 72)


if __name__ == "__main__":
    main()
