"""
Unit & Integration tests for Member 3 Attack & Access Simulation Scenarios.
"""
import pytest

from backend.app.policy.pdp import PolicyDecisionPoint
from backend.app.siem.detector import siem_detector
from backend.app.simulator.scenarios import ScenarioSimulator
from backend.app.reports.generator import ReportGenerator
from backend.app.auth.idp import USERS_DB
from backend.app.microsegmentation.nftables_driver import nft_enforcer


@pytest.fixture
def simulator():
    siem_detector.reset()
    nft_enforcer.quarantined_ips.clear()
    nft_enforcer.dynamic_leases.clear()
    ReportGenerator.reset_latency_samples()
    for u in USERS_DB.values():
        u["failed_attempts"] = 0
        u["locked_until"] = 0

    audit_events = []
    emitted = []

    def audit_logger(**kwargs):
        evt = {"id": f"evt_{len(audit_events) + 1}", **kwargs}
        audit_events.append(evt)
        return evt

    def emit_cb(event_type, data):
        emitted.append((event_type, data))

    sim = ScenarioSimulator(
        pdp=PolicyDecisionPoint(),
        emit_callback=emit_cb,
        audit_logger=audit_logger,
    )
    return sim, audit_events, emitted


class TestAttackSimulator:
    def test_list_scenarios_includes_all_10(self, simulator):
        sim, _, _ = simulator
        catalog = sim.list_scenarios()
        ids = {item["id"] for item in catalog}
        assert ids == {
            "legitimate",
            "trust_decay",
            "lateral_attack",
            "posture_degrade",
            "brute_force",
            "impossible_travel",
            "behavioral_anomaly",
            "suspicious_access",
            "coordinated_attack",
            "password_spray",
        }

    def test_unknown_scenario_raises_value_error(self, simulator):
        sim, _, _ = simulator
        with pytest.raises(ValueError):
            sim.run_scenario("nonexistent_scenario")

    def test_core_6_scenarios_execute_and_record_latency(self, simulator):
        sim, audit_events, _ = simulator

        r1 = sim.run_scenario("legitimate")
        assert r1["pdp_decision"] == "ALLOW"

        r2 = sim.run_scenario("trust_decay")
        assert r2["decay_points_lost"] > 0

        r3 = sim.run_scenario("lateral_attack")
        assert r3["microsegmentation_action"] == "BLOCKED_LATERAL_BREACH"
        assert r3["incident_id"] is not None
        assert r3["ip_quarantined"] is True

        r4 = sim.run_scenario("posture_degrade")
        assert r4["pdp_decision"] in ("QUARANTINE", "DENY")
        assert r4["device_quarantined"] is True

        r5 = sim.run_scenario("brute_force")
        assert r5["ip_quarantined"] is True
        assert r5["incident_id"] is not None

        r6 = sim.run_scenario("impossible_travel")
        assert "STEP_UP" in r6["decision"]
        assert r6["distance_km"] > 10_000

        assert len(audit_events) == 6
        lat = ReportGenerator.get_latency_stats()
        assert lat["sample_count"] >= 3

    def test_new_behavioral_and_suspicious_access_scenarios(self, simulator):
        sim, _, _ = simulator

        r7 = sim.run_scenario("behavioral_anomaly")
        assert "NEW_DEVICE_ANOMALY" in r7["anomalies_detected"]
        assert "OFF_HOURS_SENSITIVE_ACCESS" in r7["anomalies_detected"]
        assert r7["pdp_decision"] == "DENY"

        r8 = sim.run_scenario("suspicious_access")
        assert "ENDPOINT_ENUMERATION" in r8["alerts_triggered"]
        assert "REPEATED_ACCESS_DENIALS" in r8["alerts_triggered"]

    def test_coordinated_attack_and_password_spray_scenarios(self, simulator):
        sim, _, _ = simulator

        r9 = sim.run_scenario("coordinated_attack")
        assert r9["escalated_severity"] == "CRITICAL"
        assert r9["correlated_alert_count"] >= 3
        assert r9["ip_quarantined"] is True
        assert r9["device_quarantined"] is True
        assert r9["attack_pattern"] == "CREDENTIAL_COMPROMISE_TO_LATERAL_MOVEMENT"

        r10 = sim.run_scenario("password_spray")
        assert r10["ip_quarantined"] is True
        assert "PASSWORD_SPRAYING_ATTACK" in r10["alerts_triggered"]
