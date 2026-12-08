"""
IP and Device Quarantine Registry with TTL, Escalating Penalties, and Audit History.
"""
from typing import Dict, Any, List, Optional, Set
import time


DEFAULT_QUARANTINE_TTL_SEC = 900  # 15 minutes


class QuarantineManager:
    """Manages IP and device quarantines with TTL expiration and escalation tracking."""

    def __init__(self, base_ttl_sec: int = DEFAULT_QUARANTINE_TTL_SEC):
        self.base_ttl_sec = base_ttl_sec
        self.ip_records: Dict[str, Dict[str, Any]] = {}
        self.device_records: Dict[str, Dict[str, Any]] = {}
        self.offense_counts: Dict[str, int] = {}
        self.history: List[Dict[str, Any]] = []
        self.max_history = 500

    def _record_history(
        self,
        entity: str,
        entity_type: str,
        action: str,
        reason: str,
        actor: str = "SIEM_ENGINE",
        ttl_sec: Optional[int] = None,
        incident_id: Optional[str] = None,
        now: Optional[float] = None,
    ) -> None:
        ts = now if now is not None else time.time()
        entry = {
            "timestamp": ts,
            "entity": entity,
            "entity_type": entity_type,
            "action": action,  # QUARANTINED, RELEASED, EXPIRED
            "reason": reason,
            "actor": actor,
            "ttl_sec": ttl_sec,
            "incident_id": incident_id,
        }
        self.history.insert(0, entry)
        if len(self.history) > self.max_history:
            self.history.pop()

    def _compute_escalated_ttl(self, entity: str, override_ttl: Optional[int]) -> tuple[int, int]:
        count = self.offense_counts.get(entity, 0) + 1
        self.offense_counts[entity] = count
        if override_ttl is not None:
            return int(override_ttl), count
        # Escalate: 1st = 1x (15m), 2nd = 2x (30m), 3rd+ = 4x (60m)
        multiplier = 1 if count == 1 else (2 if count == 2 else 4)
        return self.base_ttl_sec * multiplier, count

    def prune_expired(
        self,
        quarantined_ips_set: Optional[Set[str]] = None,
        quarantined_devices_set: Optional[Set[str]] = None,
        now: Optional[float] = None,
    ) -> List[str]:
        """Remove expired quarantines and sync legacy sets."""
        ts = now if now is not None else time.time()
        expired: List[str] = []

        for ip in list(self.ip_records.keys()):
            rec = self.ip_records[ip]
            if rec["expires_at"] <= ts:
                self.ip_records.pop(ip, None)
                if quarantined_ips_set is not None:
                    quarantined_ips_set.discard(ip)
                expired.append(ip)
                self._record_history(
                    entity=ip,
                    entity_type="IP",
                    action="EXPIRED",
                    reason=f"Quarantine TTL ({rec['ttl_sec']}s) elapsed",
                    actor="AUTO_EXPIRY",
                    now=ts,
                )

        for dev in list(self.device_records.keys()):
            rec = self.device_records[dev]
            if rec["expires_at"] <= ts:
                self.device_records.pop(dev, None)
                if quarantined_devices_set is not None:
                    quarantined_devices_set.discard(dev)
                expired.append(dev)
                self._record_history(
                    entity=dev,
                    entity_type="DEVICE",
                    action="EXPIRED",
                    reason=f"Quarantine TTL ({rec['ttl_sec']}s) elapsed",
                    actor="AUTO_EXPIRY",
                    now=ts,
                )

        return expired

    def sync_external_sets(
        self,
        quarantined_ips_set: Optional[Set[str]],
        quarantined_devices_set: Optional[Set[str]],
        now: Optional[float] = None,
    ) -> None:
        """Keep ip_records/device_records in sync if callers mutate legacy sets directly."""
        ts = now if now is not None else time.time()
        if quarantined_ips_set is not None:
            for ip in list(self.ip_records.keys()):
                if ip not in quarantined_ips_set:
                    self.ip_records.pop(ip, None)
            for ip in list(quarantined_ips_set):
                if ip not in self.ip_records:
                    self.quarantine_ip(
                        ip=ip,
                        reason="External / Manual Quarantine",
                        severity="HIGH",
                        auto=False,
                        quarantined_ips_set=quarantined_ips_set,
                        now=ts,
                    )
        if quarantined_devices_set is not None:
            for dev in list(self.device_records.keys()):
                if dev not in quarantined_devices_set:
                    self.device_records.pop(dev, None)
            for dev in list(quarantined_devices_set):
                if dev not in self.device_records:
                    self.quarantine_device(
                        device_id=dev,
                        reason="External / Manual Device Quarantine",
                        severity="HIGH",
                        auto=False,
                        quarantined_devices_set=quarantined_devices_set,
                        now=ts,
                    )

    def quarantine_ip(
        self,
        ip: str,
        reason: str,
        severity: str = "CRITICAL",
        ttl_sec: Optional[int] = None,
        incident_id: Optional[str] = None,
        username: Optional[str] = None,
        auto: bool = True,
        quarantined_ips_set: Optional[Set[str]] = None,
        now: Optional[float] = None,
    ) -> Dict[str, Any]:
        ts = now if now is not None else time.time()
        self.prune_expired(quarantined_ips_set=quarantined_ips_set, now=ts)
        effective_ttl, offense_count = self._compute_escalated_ttl(f"ip:{ip}", ttl_sec)
        record = {
            "entity": ip,
            "entity_type": "IP",
            "reason": reason,
            "severity": severity,
            "quarantined_at": ts,
            "expires_at": ts + effective_ttl,
            "ttl_sec": effective_ttl,
            "offense_count": offense_count,
            "auto_quarantined": auto,
            "incident_id": incident_id,
            "associated_user": username,
        }
        self.ip_records[ip] = record
        if quarantined_ips_set is not None:
            quarantined_ips_set.add(ip)

        self._record_history(
            entity=ip,
            entity_type="IP",
            action="QUARANTINED",
            reason=reason,
            actor="SIEM_AUTO" if auto else "SECOPS_MANUAL",
            ttl_sec=effective_ttl,
            incident_id=incident_id,
            now=ts,
        )
        return record

    def quarantine_device(
        self,
        device_id: str,
        reason: str,
        severity: str = "HIGH",
        ttl_sec: Optional[int] = None,
        username: Optional[str] = None,
        incident_id: Optional[str] = None,
        auto: bool = True,
        quarantined_devices_set: Optional[Set[str]] = None,
        now: Optional[float] = None,
    ) -> Dict[str, Any]:
        ts = now if now is not None else time.time()
        self.prune_expired(quarantined_devices_set=quarantined_devices_set, now=ts)
        effective_ttl, offense_count = self._compute_escalated_ttl(f"device:{device_id}", ttl_sec)
        record = {
            "entity": device_id,
            "entity_type": "DEVICE",
            "reason": reason,
            "severity": severity,
            "quarantined_at": ts,
            "expires_at": ts + effective_ttl,
            "ttl_sec": effective_ttl,
            "offense_count": offense_count,
            "auto_quarantined": auto,
            "incident_id": incident_id,
            "associated_user": username,
        }
        self.device_records[device_id] = record
        if quarantined_devices_set is not None:
            quarantined_devices_set.add(device_id)

        self._record_history(
            entity=device_id,
            entity_type="DEVICE",
            action="QUARANTINED",
            reason=reason,
            actor="SIEM_AUTO" if auto else "SECOPS_MANUAL",
            ttl_sec=effective_ttl,
            incident_id=incident_id,
            now=ts,
        )
        return record

    def is_ip_quarantined(
        self,
        ip: str,
        quarantined_ips_set: Optional[Set[str]] = None,
        now: Optional[float] = None,
    ) -> bool:
        ts = now if now is not None else time.time()
        if quarantined_ips_set is not None:
            self.sync_external_sets(quarantined_ips_set, None, now=ts)
        self.prune_expired(quarantined_ips_set=quarantined_ips_set, now=ts)
        return ip in self.ip_records

    def is_device_quarantined(
        self,
        device_id: str,
        quarantined_devices_set: Optional[Set[str]] = None,
        now: Optional[float] = None,
    ) -> bool:
        ts = now if now is not None else time.time()
        if quarantined_devices_set is not None:
            self.sync_external_sets(None, quarantined_devices_set, now=ts)
        self.prune_expired(quarantined_devices_set=quarantined_devices_set, now=ts)
        return device_id in self.device_records

    def clear_quarantine(
        self,
        entity: str,
        actor: str = "SECOPS_MANUAL",
        reason: str = "Manual quarantine release",
        quarantined_ips_set: Optional[Set[str]] = None,
        quarantined_devices_set: Optional[Set[str]] = None,
        now: Optional[float] = None,
    ) -> bool:
        ts = now if now is not None else time.time()
        released = False

        if entity in self.ip_records or (quarantined_ips_set and entity in quarantined_ips_set):
            self.ip_records.pop(entity, None)
            if quarantined_ips_set is not None:
                quarantined_ips_set.discard(entity)
            self._record_history(
                entity=entity,
                entity_type="IP",
                action="RELEASED",
                reason=reason,
                actor=actor,
                now=ts,
            )
            released = True

        if entity in self.device_records or (quarantined_devices_set and entity in quarantined_devices_set):
            self.device_records.pop(entity, None)
            if quarantined_devices_set is not None:
                quarantined_devices_set.discard(entity)
            self._record_history(
                entity=entity,
                entity_type="DEVICE",
                action="RELEASED",
                reason=reason,
                actor=actor,
                now=ts,
            )
            released = True

        return released

    def get_details(
        self,
        quarantined_ips_set: Optional[Set[str]] = None,
        quarantined_devices_set: Optional[Set[str]] = None,
        now: Optional[float] = None,
    ) -> Dict[str, Any]:
        ts = now if now is not None else time.time()
        if quarantined_ips_set is not None and quarantined_devices_set is not None:
            self.sync_external_sets(quarantined_ips_set, quarantined_devices_set, now=ts)
        self.prune_expired(
            quarantined_ips_set=quarantined_ips_set,
            quarantined_devices_set=quarantined_devices_set,
            now=ts,
        )
        return {
            "ips": list(self.ip_records.keys()),
            "devices": list(self.device_records.keys()),
            "ip_details": [
                {**rec, "ttl_remaining_sec": max(0, int(rec["expires_at"] - ts))}
                for rec in self.ip_records.values()
            ],
            "device_details": [
                {**rec, "ttl_remaining_sec": max(0, int(rec["expires_at"] - ts))}
                for rec in self.device_records.values()
            ],
            "history": self.history[:50],
        }
