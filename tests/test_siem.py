"""
Unit tests for Member 3 SIEM Threat Detection, UEBA Behavioral Analytics,
Suspicious Access Pattern Detection, Alert Correlation, Quarantine, and Incident History.
"""
import time
import pytest

from backend.app.siem.detector import ThreatDetector
from backend.app.siem.geo import haversine_km
from backend.app.siem.incidents import classify_severity


@pytest.fixture
def detector():
    det = ThreatDetector()
    det.reset()
    return det


class TestBruteForceDetection:
    def test_rapid_single_ip_brute_force_quarantines_ip(self, detector):
        t0 = 1_700_000_000.0
        assert detector.record_login_attempt("198.51.100.10", "alice_admin", False, timestamp=t0) is None
        assert detector.record_login_attempt("198.51.100.10", "alice_admin", False, timestamp=t0 + 5) is None
        alert = detector.record_login_attempt("198.51.100.10", "alice_admin", False, timestamp=t0 + 10)

        assert alert is not None
        assert alert["threat_type"] == "BRUTE_FORCE_ATTACK"
        assert alert["severity"] == "CRITICAL"
        assert detector.is_ip_quarantined("198.51.100.10", now=t0 + 11) is True

    def test_old_attempts_outside_window_do_not_trigger(self, detector):
        t0 = 1_700_000_000.0
        assert detector.record_login_attempt("198.51.100.11", "bob_finance", False, timestamp=t0) is None
        assert detector.record_login_attempt("198.51.100.11", "bob_finance", False, timestamp=t0 + 130) is None
        assert detector.record_login_attempt("198.51.100.11", "bob_finance", False, timestamp=t0 + 260) is None
        assert detector.is_ip_quarantined("198.51.100.11", now=t0 + 261) is False

    def test_password_spraying_across_multiple_accounts(self, detector):
        t0 = 1_700_000_000.0
        assert detector.record_login_attempt("203.0.113.50", "alice_admin", False, timestamp=t0) is None
        assert detector.record_login_attempt("203.0.113.50", "bob_finance", False, timestamp=t0 + 2) is None
        alert = detector.record_login_attempt("203.0.113.50", "carol_hr", False, timestamp=t0 + 4)

        assert alert is not None
        assert alert["threat_type"] == "PASSWORD_SPRAYING_ATTACK"
        assert detector.is_ip_quarantined("203.0.113.50", now=t0 + 5) is True

    def test_distributed_brute_force_across_multiple_ips(self, detector):
        t0 = 1_700_000_000.0
        detector.record_login_attempt("198.51.100.1", "alice_admin", False, timestamp=t0)
        detector.record_login_attempt("198.51.100.1", "alice_admin", False, timestamp=t0 + 1)
        detector.record_login_attempt("198.51.100.2", "alice_admin", False, timestamp=t0 + 2)
        alert = detector.record_login_attempt("198.51.100.2", "alice_admin", False, timestamp=t0 + 3)

        assert alert is not None
        assert alert["threat_type"] == "DISTRIBUTED_BRUTE_FORCE"
        assert detector.is_ip_quarantined("198.51.100.1", now=t0 + 4) is True
        assert detector.is_ip_quarantined("198.51.100.2", now=t0 + 4) is True

    def test_success_after_repeated_failures_raises_compromise_alert(self, detector):
        t0 = 1_700_000_000.0
        for i in range(3):
            detector.record_login_attempt("198.51.100.88", "bob_finance", False, timestamp=t0 + i)
        alert = detector.record_login_attempt("198.51.100.88", "bob_finance", True, timestamp=t0 + 10)

        assert alert is not None
        assert alert["threat_type"] == "SUSPICIOUS_LOGIN_AFTER_BRUTE_FORCE"
        assert alert["severity"] == "CRITICAL"


class TestImpossibleTravelDetection:
    def test_haversine_distance_accuracy(self):
        # New York to Tokyo is roughly 10,850 km
        dist = haversine_km(40.7128, -74.0060, 35.6762, 139.6503)
        assert 10_500 <= dist <= 11_200

    def test_impossible_travel_ny_to_tokyo_in_4_hours_detected(self, detector):
        t0 = 1_700_000_000.0
        assert detector.check_impossible_travel("bob_finance", "United States", "198.51.100.12", timestamp=t0) is None
        # 4 hours later in Tokyo (~2,700 km/h > 950 km/h commercial flight ceiling)
        alert = detector.check_impossible_travel("bob_finance", "Japan", "203.0.113.89", timestamp=t0 + 4 * 3600)

        assert alert is not None
        assert alert["threat_type"] == "IMPOSSIBLE_TRAVEL_ANOMALY"
        assert alert["metadata"]["distance_km"] > 10_000
        assert alert["metadata"]["required_speed_kmh"] > 950.0

    def test_plausible_travel_london_to_paris_in_3_hours_not_flagged(self, detector):
        t0 = 1_700_000_000.0
        assert detector.check_impossible_travel("carol_hr", "United Kingdom", "198.51.100.20", timestamp=t0) is None
        # ~344 km in 3 hours = ~115 km/h (Eurostar plausible)
        alert = detector.check_impossible_travel("carol_hr", "France", "198.51.100.21", timestamp=t0 + 3 * 3600)
        assert alert is None


class TestBehavioralAndAccessPatterns:
    def test_behavioral_new_device_and_off_hours_detection(self, detector):
        for hr in (9, 10, 14):
            detector.behavior_analyzer.record_baseline_observation(
                username="carol_hr",
                device_id="DEV-CORP-WIN-03",
                source_ip="10.0.2.55",
                resource="/api/protected/hr/directory",
                hour_override=hr,
            )

        res = detector.analyze_behavior(
            username="carol_hr",
            role="HR",
            device_id="DEV-UNKNOWN-99",
            source_ip="198.51.100.99",
            resource="/api/protected/hr/payroll",
            hour_override=2,
            update_baseline=False,
        )
        assert "NEW_DEVICE_ANOMALY" in res["anomalies_detected"]
        assert "OFF_HOURS_SENSITIVE_ACCESS" in res["anomalies_detected"]
        assert res["risk_score"] >= 50.0
        assert len(res["alerts"]) == 2

    def test_behavioral_request_velocity_and_risk_spike(self, detector):
        t0 = 1_700_000_000.0
        # Establish prior trust score
        detector.analyze_behavior(
            username="bob_finance",
            role="FINANCE",
            device_id="DEV-CORP-WIN-02",
            resource="/api/protected/finance/accounts",
            trust_score=95.0,
            timestamp=t0,
        )
        # Rapid 10 requests in 10 seconds
        for i in range(10):
            detector.record_access_event(
                username="bob_finance",
                role="FINANCE",
                resource="/api/protected/finance/accounts",
                decision="ALLOW",
                source_ip="10.0.2.45",
                device_id="DEV-CORP-WIN-02",
                timestamp=t0 + i + 1,
                trust_score=95.0 if i < 9 else 40.0,
            )
        types = {a["threat_type"] for a in detector.get_alerts(limit=50)}
        assert "ABNORMAL_REQUEST_VELOCITY" in types
        assert "SESSION_RISK_SPIKE" in types

    def test_suspicious_access_enumeration_and_repeated_denials(self, detector):
        t0 = 1_700_000_000.0
        endpoints = [
            ("/api/protected/hr/payroll", "HR_ZONE"),
            ("/api/protected/finance/accounts", "FINANCE_ZONE"),
            ("/api/protected/finance/transfer", "FINANCE_ZONE"),
            ("/api/protected/admin/cluster-health", "ADMIN_CORE"),
        ]
        for idx, (ep, zone) in enumerate(endpoints):
            detector.record_access_event(
                username="dave_dev",
                role="EMPLOYEE",
                resource=ep,
                decision="DENY",
                source_ip="10.0.2.99",
                device_id="DEV-CORP-LINUX-04",
                target_zone=zone,
                timestamp=t0 + idx,
            )

        types = {a["threat_type"] for a in detector.get_alerts(limit=50)}
        assert "REPEATED_ACCESS_DENIALS" in types
        assert "ENDPOINT_ENUMERATION" in types
        assert "PRIVILEGE_ESCALATION_ANOMALY" in types

    def test_sensitive_data_exfiltration_burst_quarantines_device(self, detector):
        t0 = 1_700_000_000.0
        for i in range(3):
            detector.record_access_event(
                username="bob_finance",
                role="FINANCE",
                resource="/api/protected/finance/transfer",
                decision="ALLOW",
                action="POST",
                source_ip="10.0.2.45",
                device_id="DEV-CORP-WIN-02",
                target_zone="FINANCE_ZONE",
                timestamp=t0 + i,
            )
        types = {a["threat_type"] for a in detector.get_alerts(limit=50)}
        assert "SENSITIVE_DATA_EXFILTRATION_RISK" in types
        assert detector.is_device_quarantined("DEV-CORP-WIN-02", now=t0 + 5) is True


class TestAlertCorrelationAndIncidents:
    def test_multi_stage_kill_chain_correlates_into_critical_incident(self, detector):
        t0 = 1_700_000_000.0
        detector.user_locations["dave_dev"] = {
            "country": "United States",
            "city": "New York",
            "lat": 40.7128,
            "lon": -74.0060,
            "ip": "10.0.2.40",
            "timestamp": t0 - 120,
        }
        a1 = detector.check_impossible_travel(
            "dave_dev", "Russia", "203.0.113.175", device_id="DEV-ROGUE-01", timestamp=t0
        )
        a2 = detector.record_lateral_movement_attempt(
            source_ip="203.0.113.175",
            source_zone="USER_CORPORATE",
            target_zone="FINANCE_ZONE",
            username="dave_dev",
            device_id="DEV-ROGUE-01",
            timestamp=t0 + 5,
        )

        assert a1["incident_id"] == a2["incident_id"]
        inc = detector.get_incident(a1["incident_id"])
        assert inc is not None
        assert inc["correlated"] is True
        assert inc["alert_count"] == 2
        assert inc["severity"] == "CRITICAL"
        assert inc["attack_pattern"] == "CREDENTIAL_COMPROMISE_TO_LATERAL_MOVEMENT"

    def test_severity_classification_and_incident_lifecycle(self, detector):
        sev, score = classify_severity("OFF_HOURS_SENSITIVE_ACCESS", target_zone="ADMIN_CORE", repeat_count=2)
        assert sev in ("HIGH", "MEDIUM")
        assert score >= 60.0

        alert = detector.create_alert(
            threat_type="OFF_HOURS_SENSITIVE_ACCESS",
            severity="MEDIUM",
            source_ip="10.0.2.70",
            username="carol_hr",
            description="Test off hours access",
            remediation="Step-up MFA",
        )
        inc_id = alert["incident_id"]
        detector.acknowledge_alert(alert["id"])
        assert detector.alerts[0]["acknowledged"] is True

        updated = detector.update_incident_status(inc_id, "INVESTIGATING", actor="alice_admin", notes="Triaging")
        assert updated["status"] == "INVESTIGATING"

        resolved = detector.update_incident_status(inc_id, "RESOLVED", actor="alice_admin", notes="False alarm")
        assert resolved["status"] == "RESOLVED"
        assert resolved["resolved_at"] is not None

        with pytest.raises(ValueError):
            detector.update_incident_status(inc_id, "INVALID_STATE")


class TestQuarantineLogic:
    def test_quarantine_ttl_escalation_and_auto_expiry(self, detector):
        t0 = 1_700_000_000.0
        rec1 = detector.quarantine_ip("198.51.100.77", reason="FIRST_OFFENSE", now=t0)
        assert rec1["ttl_sec"] == 900
        assert detector.is_ip_quarantined("198.51.100.77", now=t0 + 100) is True
        # Expires after 900s
        assert detector.is_ip_quarantined("198.51.100.77", now=t0 + 901) is False

        # Second offense escalates TTL to 1800s
        rec2 = detector.quarantine_ip("198.51.100.77", reason="REPEAT_OFFENSE", now=t0 + 950)
        assert rec2["ttl_sec"] == 1800
        assert rec2["offense_count"] == 2

        # Manual release clears both set and record and logs history
        assert detector.clear_quarantine("198.51.100.77") is True
        assert "198.51.100.77" not in detector.quarantined_ips
        details = detector.get_quarantined_details(now=t0 + 960)
        assert any(h["action"] == "RELEASED" for h in details["history"])
