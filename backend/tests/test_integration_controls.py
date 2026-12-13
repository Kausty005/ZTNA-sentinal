"""
Integration regression tests for reconciled Zero Trust controls:
- Dev-only ZTNA_BOOTSTRAP_DEMO_MFA fail-closed gating & RFC 6238 TOTP enrollment
- Trusted reverse-proxy X-Forwarded-For enforcement via ZTNA_TRUSTED_PROXY_IPS
- Micro-segmentation gateway endpoints (/api/network/nftables, matrix, allowlist, quarantine, test-lateral-movement)
- Simulator safety around admin session self-quarantine
"""
import copy
from pathlib import Path
import sys

from fastapi.testclient import TestClient
import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import config, main  # noqa: E402
from app.auth import tokens  # noqa: E402
from app.auth.idp import USERS_DB, IdentityProvider  # noqa: E402
from app.auth.tokens import ACTIVE_SESSIONS, create_access_token  # noqa: E402
from app.microsegmentation.allowlist import allowlist_manager  # noqa: E402
from app.microsegmentation.gateway import TRAFFIC_FLOW_HISTORY  # noqa: E402
from app.microsegmentation.nftables_driver import nft_enforcer  # noqa: E402
from app.siem.detector import siem_detector  # noqa: E402


@pytest.fixture(autouse=True)
def reset_state():
    users_snapshot = copy.deepcopy(USERS_DB)
    policies_snapshot = copy.deepcopy(main.pdp_engine.policies)
    rules_snapshot = copy.deepcopy(allowlist_manager.rules)
    flows_snapshot = list(TRAFFIC_FLOW_HISTORY)
    ACTIVE_SESSIONS.clear()
    tokens._WS_TICKETS.clear()
    main.AUDIT_LOGS.clear()
    siem_detector.reset()
    nft_enforcer.quarantined_ips.clear()
    nft_enforcer.dynamic_leases.clear()
    yield
    USERS_DB.clear()
    USERS_DB.update(users_snapshot)
    main.pdp_engine.policies = policies_snapshot
    allowlist_manager.rules = rules_snapshot
    TRAFFIC_FLOW_HISTORY.clear()
    TRAFFIC_FLOW_HISTORY.extend(flows_snapshot)
    ACTIVE_SESSIONS.clear()
    tokens._WS_TICKETS.clear()
    main.AUDIT_LOGS.clear()
    siem_detector.reset()
    nft_enforcer.quarantined_ips.clear()
    nft_enforcer.dynamic_leases.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


def _issue_session_headers(
    *,
    username: str,
    role: str,
    device_id: str,
    mfa_verified: bool,
    trust_score: float = 95.0,
    status: str = "ACTIVE",
):
    token_data = create_access_token(
        username=username,
        role=role,
        device_id=device_id,
        initial_trust_score=trust_score,
        mfa_verified=mfa_verified,
        metadata={
            "device_telemetry": {
                "device_id": device_id,
                "os_type": "macOS" if role == "ADMIN" else "Windows",
                "disk_encrypted": True,
                "antivirus_active": True,
                "firewall_active": True,
                "jailbroken_or_rooted": False,
            },
            "country": "United States",
            "source_ip": "10.0.2.10",
            "source_zone": "USER_CORPORATE",
            "anomalies": [],
        },
        source_ip="10.0.2.10",
        initial_status=status,
    )
    return {
        "Authorization": f"Bearer {token_data['access_token']}",
        "X-Device-Id": device_id,
    }


def test_demo_mfa_bootstrap_fails_closed_by_default_and_in_production(monkeypatch):
    monkeypatch.delenv("ZTNA_BOOTSTRAP_DEMO_MFA", raising=False)
    monkeypatch.setenv("ZTNA_ENV", "development")
    assert config.resolve_demo_mfa_bootstrap_enabled() is False

    monkeypatch.setenv("ZTNA_BOOTSTRAP_DEMO_MFA", "true")
    assert config.resolve_demo_mfa_bootstrap_enabled() is True

    monkeypatch.setenv("ZTNA_ENV", "production")
    assert config.resolve_demo_mfa_bootstrap_enabled() is False

    monkeypatch.setenv("ZTNA_ENV", "development")
    monkeypatch.setenv("ZTNA_BOOTSTRAP_DEMO_MFA", "invalid_bool")
    with pytest.raises(ValueError):
        config.resolve_demo_mfa_bootstrap_enabled()


def test_bootstrap_demo_mfa_secrets_enrolls_valid_totp_without_static_123456(monkeypatch, capsys):
    monkeypatch.setenv("ZTNA_ENV", "development")
    monkeypatch.setenv("ZTNA_BOOTSTRAP_DEMO_MFA", "true")
    admin_secret = "JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP"
    fin_secret = "NB2HI4DTHIXS6ZDFMVRGKYLUMU2GC3TJ"
    monkeypatch.setenv("ZTNA_DEMO_ADMIN_TOTP_SECRET", admin_secret)
    monkeypatch.setenv("ZTNA_DEMO_FINANCE_TOTP_SECRET", fin_secret)

    bootstrapped = main.bootstrap_demo_mfa_secrets()
    assert set(bootstrapped.keys()) == {"alice_admin", "bob_finance"}
    assert USERS_DB["alice_admin"]["mfa_secret"] == admin_secret
    assert USERS_DB["bob_finance"]["mfa_secret"] == fin_secret
    assert IdentityProvider.verify_mfa("alice_admin", "123456") is False

    out = capsys.readouterr().out
    assert "[ZTNA-DEMO-MFA] user=alice_admin" in out

    # Disabled in production
    monkeypatch.setenv("ZTNA_ENV", "production")
    assert main.bootstrap_demo_mfa_secrets() == {}


def test_trusted_proxy_ip_resolution_ignores_spoofed_xff(monkeypatch):
    monkeypatch.setenv("ZTNA_TRUSTED_PROXY_IPS", "10.0.2.30,172.20.0.0/16")
    nets = config.resolve_trusted_proxy_networks()
    assert len(nets) == 2

    with pytest.raises(ValueError):
        config.resolve_trusted_proxy_networks("not_a_cidr")

    class _DummyClient:
        def __init__(self, host):
            self.host = host

    class _DummyReq:
        def __init__(self, host, xff=""):
            self.client = _DummyClient(host)
            self.headers = {"x-forwarded-for": xff} if xff else {}

    # Untrusted peer cannot spoof X-Forwarded-For
    untrusted = _DummyReq("203.0.113.99", xff="10.0.2.10")
    assert main._resolve_trusted_client_ip(untrusted, "10.0.5.10") == "203.0.113.99"

    # Trusted proxy peer strips trusted hop right-to-left and uses client IP
    trusted = _DummyReq("10.0.2.30", xff="10.0.2.45, 10.0.2.30")
    assert main._resolve_trusted_client_ip(trusted, "10.0.5.10") == "10.0.2.45"


def test_restored_microsegmentation_endpoints_enforce_ztna_and_work_end_to_end(client, monkeypatch):
    # Unauthenticated fail-closed
    for method, path in [
        ("get", "/api/network/nftables"),
        ("get", "/api/network/matrix"),
        ("get", "/api/network/allowlist"),
        ("post", "/api/network/test-lateral-movement"),
    ]:
        assert getattr(client, method)(path).status_code == 401

    # Non-admin denied
    fin_hdrs = _issue_session_headers(
        username="bob_finance",
        role="FINANCE",
        device_id="DEV-CORP-WIN-02",
        mfa_verified=True,
    )
    assert client.get("/api/network/nftables", headers=fin_hdrs).status_code == 403
    assert client.get("/api/network/matrix", headers=fin_hdrs).status_code == 403
    assert client.post("/api/network/quarantine?ip=198.51.100.77", headers=fin_hdrs).status_code == 403

    # Step-up Admin succeeds
    admin_hdrs = _issue_session_headers(
        username="alice_admin",
        role="ADMIN",
        device_id="DEV-CORP-MAC-01",
        mfa_verified=True,
    )
    nft = client.get("/api/network/nftables", headers=admin_hdrs)
    assert nft.status_code == 200 and "DROP" in nft.json()["default_policy"]

    mat = client.get("/api/network/matrix", headers=admin_hdrs)
    assert mat.status_code == 200
    assert mat.json()["matrix"]["HR_ZONE"]["FINANCE_ZONE"]["posture"] == "DEFAULT_DENY"

    # Allowlist CRUD
    created = client.post(
        "/api/network/allowlist",
        headers=admin_hdrs,
        json={
            "id": "AL-PYTEST-01",
            "name": "HR->Admin Telemetry",
            "source_zone": "HR_ZONE",
            "dest_zone": "ADMIN_CORE",
            "protocol": "TCP",
            "ports": [9100],
            "requires_ztna_token": True,
            "min_trust": 85,
            "allowed_roles": ["ADMIN"],
            "enabled": True,
        },
    )
    assert created.status_code == 200 and created.json()["rule"]["id"] == "AL-PYTEST-01"

    toggled = client.post("/api/network/allowlist/AL-PYTEST-01/toggle", headers=admin_hdrs)
    assert toggled.status_code == 200 and toggled.json()["rule"]["enabled"] is False

    deleted = client.delete("/api/network/allowlist/AL-PYTEST-01", headers=admin_hdrs)
    assert deleted.status_code == 200 and deleted.json()["deleted"] == "AL-PYTEST-01"

    # Manual Quarantine validates IP and quarantines cleanly
    assert client.post("/api/network/quarantine?ip=bad_ip", headers=admin_hdrs).status_code == 400
    q_res = client.post("/api/network/quarantine?ip=198.51.100.42", headers=admin_hdrs)
    assert q_res.status_code == 200
    assert siem_detector.is_ip_quarantined("198.51.100.42") is True

    # Lateral movement suite & port-aware simulate-flow gated by simulator flag
    monkeypatch.setenv("ZTNA_ENV", "production")
    assert client.post("/api/network/test-lateral-movement", headers=admin_hdrs).status_code == 403

    monkeypatch.setenv("ZTNA_ENV", "development")
    monkeypatch.setenv("ZTNA_ENABLE_SIMULATOR", "true")
    suite = client.post("/api/network/test-lateral-movement", headers=admin_hdrs)
    assert suite.status_code == 200 and suite.json()["all_passed"] is True and suite.json()["passed"] == 8

    flow_block = client.post(
        "/api/network/simulate-flow?source_zone=USER_CORPORATE&dest_zone=FINANCE_ZONE&port=5432&has_token=false&trust_score=25&user_role=GUEST",
        headers=admin_hdrs,
    )
    assert flow_block.status_code == 200 and flow_block.json()["allowed"] is False


def test_simulator_posture_and_bruteforce_preserve_active_admin_session(client, monkeypatch):
    monkeypatch.setenv("ZTNA_ENV", "development")
    monkeypatch.setenv("ZTNA_ENABLE_SIMULATOR", "true")
    admin_hdrs = _issue_session_headers(
        username="alice_admin",
        role="ADMIN",
        device_id="DEV-CORP-MAC-01",
        mfa_verified=True,
    )

    p_res = client.post("/api/simulator/run/posture_degrade", headers=admin_hdrs)
    assert p_res.status_code == 200
    b_res = client.post("/api/simulator/run/brute_force", headers=admin_hdrs)
    assert b_res.status_code == 200
    # Admin's active device/session stays unquarantined and admin report remains accessible
    assert siem_detector.is_device_quarantined("DEV-CORP-MAC-01") is False
    assert USERS_DB["alice_admin"]["locked_until"] == 0
    assert client.get("/api/reports/nist", headers=admin_hdrs).status_code == 200
