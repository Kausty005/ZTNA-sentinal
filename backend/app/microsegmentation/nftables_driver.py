"""
Linux nftables Firewall Enforcement Driver & Userspace SDN Rule Mirror.
Executes real `nft` commands on Linux with CAP_NET_ADMIN, and maintains an
authoritative compiled ruleset + telemetry state for cross-platform visibility.
"""
from typing import Dict, Any, List, Optional
import os
import platform
import shutil
import subprocess
import time


DEFAULT_NFT_CONF = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "network", "firewall", "nftables.conf")
)


class NftablesEnforcer:
    def __init__(self, conf_path: str = DEFAULT_NFT_CONF):
        self.conf_path = conf_path
        self.nft_bin = shutil.which("nft")
        self.is_linux = platform.system().lower() == "linux"
        self.kernel_enforced = False
        self.mode = "SDN_PEP_NFTABLES_SIMULATED"
        self.last_sync_ts = time.time()
        self.last_error: Optional[str] = None

        # Active kernel-mirrored enforcement state
        self.quarantined_ips: Dict[str, Dict[str, Any]] = {}
        self.dynamic_leases: Dict[str, Dict[str, Any]] = {}
        self.firewall_events: List[Dict[str, Any]] = []
        self.max_events = 200

        # Packet & counter telemetry per verdict category
        self.counters: Dict[str, int] = {
            "allow_packets": 0,
            "allowlist_pass_packets": 0,
            "pdp_lease_packets": 0,
            "default_deny_drops": 0,
            "lateral_block_drops": 0,
            "quarantine_drops": 0,
        }

        self.apply_base_policy()

    def _run_nft(self, args: List[str]) -> tuple[bool, str]:
        if not (self.is_linux and self.nft_bin):
            return False, "nft binary not available in current OS"
        try:
            proc = subprocess.run(
                [self.nft_bin, *args],
                capture_output=True,
                text=True,
                timeout=3,
                check=False,
            )
            if proc.returncode == 0:
                return True, proc.stdout.strip()
            return False, (proc.stderr or proc.stdout).strip()
        except Exception as exc:
            return False, str(exc)

    def apply_base_policy(self) -> Dict[str, Any]:
        """Validate and apply base nftables.conf when running on privileged Linux."""
        self.last_sync_ts = time.time()
        if self.is_linux and self.nft_bin and os.path.exists(self.conf_path):
            ok_syntax, msg_syntax = self._run_nft(["-c", "-f", self.conf_path])
            if ok_syntax:
                ok_apply, msg_apply = self._run_nft(["-f", self.conf_path])
                if ok_apply:
                    self.kernel_enforced = True
                    self.mode = "LINUX_KERNEL_NFTABLES"
                    self.last_error = None
                    return {"applied": True, "mode": self.mode}
                self.last_error = msg_apply
            else:
                self.last_error = msg_syntax

        self.kernel_enforced = False
        self.mode = "SDN_PEP_NFTABLES_SIMULATED"
        return {"applied": False, "mode": self.mode, "reason": self.last_error or "Userspace PEP active"}

    def _prune_expired(self) -> None:
        now = time.time()
        expired_q = [ip for ip, meta in self.quarantined_ips.items() if meta["expires_at"] <= now]
        for ip in expired_q:
            self.quarantined_ips.pop(ip, None)

        expired_leases = [k for k, meta in self.dynamic_leases.items() if meta["expires_at"] <= now]
        for k in expired_leases:
            self.dynamic_leases.pop(k, None)

    def quarantine_ip(self, ip: str, reason: str = "SIEM_THREAT", timeout_sec: int = 900) -> Dict[str, Any]:
        now = time.time()
        self._prune_expired()
        self.quarantined_ips[ip] = {
            "ip": ip,
            "reason": reason,
            "added_at": now,
            "expires_at": now + timeout_sec,
            "timeout_sec": timeout_sec,
        }
        # Revoke any active leases from this IP immediately
        revoked = self.revoke_leases_for_ip(ip)

        if self.kernel_enforced:
            self._run_nft(["add", "element", "inet", "ztna_filter", "quarantined_ips", f"{{ {ip} timeout {timeout_sec}s }}"])

        self.last_sync_ts = now
        return {
            "ip": ip,
            "quarantined": True,
            "revoked_leases": revoked,
            "nft_cmd": f"nft add element inet ztna_filter quarantined_ips {{ {ip} timeout {timeout_sec}s }}",
        }

    def release_quarantine(self, ip: str) -> Dict[str, Any]:
        self._prune_expired()
        existed = self.quarantined_ips.pop(ip, None) is not None
        if self.kernel_enforced and existed:
            self._run_nft(["delete", "element", "inet", "ztna_filter", "quarantined_ips", f"{{ {ip} }}"])
        self.last_sync_ts = time.time()
        return {
            "ip": ip,
            "released": existed,
            "nft_cmd": f"nft delete element inet ztna_filter quarantined_ips {{ {ip} }}",
        }

    def is_ip_quarantined(self, ip: str) -> bool:
        self._prune_expired()
        return ip in self.quarantined_ips

    def grant_lease(
        self,
        source_ip: str,
        dest_ip: str,
        port: int,
        protocol: str = "TCP",
        ttl_sec: int = 300,
        username: str = "unknown",
        role: str = "UNKNOWN",
        trust_score: float = 0.0,
        policy_id: str = "PDP",
        dest_zone: str = "UNKNOWN",
    ) -> Dict[str, Any]:
        self._prune_expired()
        if source_ip in self.quarantined_ips:
            return {"granted": False, "reason": "Source IP is quarantined in nftables"}

        now = time.time()
        lease_key = f"{source_ip}->{dest_ip}:{port}/{protocol.upper()}"
        lease_record = {
            "lease_id": f"nft-lease-{int(now * 1000) % 1000000}",
            "key": lease_key,
            "source_ip": source_ip,
            "dest_ip": dest_ip,
            "dest_zone": dest_zone,
            "port": int(port),
            "protocol": protocol.upper(),
            "username": username,
            "role": role,
            "trust_score": trust_score,
            "policy_id": policy_id,
            "granted_at": now,
            "expires_at": now + ttl_sec,
            "ttl_sec": ttl_sec,
            "nft_element": f"{source_ip} . {dest_ip} . {int(port)} timeout {ttl_sec}s",
        }
        self.dynamic_leases[lease_key] = lease_record

        if self.kernel_enforced:
            self._run_nft([
                "add", "element", "inet", "ztna_filter", "dynamic_ztna_leases",
                f"{{ {source_ip} . {dest_ip} . {int(port)} timeout {ttl_sec}s }}"
            ])

        self.last_sync_ts = now
        return {"granted": True, **lease_record}

    def revoke_leases_for_ip(self, source_ip: str) -> int:
        self._prune_expired()
        keys = [k for k, v in self.dynamic_leases.items() if v["source_ip"] == source_ip]
        for k in keys:
            lease = self.dynamic_leases.pop(k)
            if self.kernel_enforced:
                self._run_nft([
                    "delete", "element", "inet", "ztna_filter", "dynamic_ztna_leases",
                    f"{{ {lease['source_ip']} . {lease['dest_ip']} . {lease['port']} }}"
                ])
        if keys:
            self.last_sync_ts = time.time()
        return len(keys)

    def has_active_lease(self, source_ip: str, dest_ip: str, port: int, protocol: str = "TCP") -> Optional[Dict[str, Any]]:
        self._prune_expired()
        lease_key = f"{source_ip}->{dest_ip}:{int(port)}/{protocol.upper()}"
        return self.dynamic_leases.get(lease_key)

    def record_verdict(
        self,
        chain: str,
        verdict: str,
        prefix: str,
        source_ip: str,
        dest_ip: str,
        port: int,
        protocol: str = "TCP",
        reason: str = "",
    ) -> Dict[str, Any]:
        now = time.time()
        if verdict == "ACCEPT":
            self.counters["allow_packets"] += 1
            if "PDP-LEASE" in prefix:
                self.counters["pdp_lease_packets"] += 1
            else:
                self.counters["allowlist_pass_packets"] += 1
        else:
            if "QUARANTINE" in prefix:
                self.counters["quarantine_drops"] += 1
            elif "LATERAL" in prefix:
                self.counters["lateral_block_drops"] += 1
            else:
                self.counters["default_deny_drops"] += 1

        log_line = (
            f"{time.strftime('%H:%M:%S', time.localtime(now))} kernel: {prefix} "
            f"IN=br-ztna OUT=br-target SRC={source_ip} DST={dest_ip} "
            f"PROTO={protocol.upper()} DPT={port} VERDICT={verdict}"
        )
        evt = {
            "id": f"nft_{int(now * 1000) % 1000000}",
            "timestamp": now,
            "chain": chain,
            "verdict": verdict,
            "prefix": prefix,
            "source_ip": source_ip,
            "dest_ip": dest_ip,
            "port": port,
            "protocol": protocol.upper(),
            "reason": reason,
            "log_line": log_line,
        }
        self.firewall_events.insert(0, evt)
        if len(self.firewall_events) > self.max_events:
            self.firewall_events.pop()
        return evt

    def render_live_ruleset(self, allowlist_rules: Optional[List[Dict[str, Any]]] = None) -> str:
        """Render an accurate live nftables ruleset snapshot including dynamic sets & counters."""
        self._prune_expired()
        if self.kernel_enforced:
            ok, out = self._run_nft(["list", "table", "inet", "ztna_filter"])
            if ok and out:
                return out

        q_elements = ", ".join(
            f"{ip} timeout {max(1, int(meta['expires_at'] - time.time()))}s"
            for ip, meta in self.quarantined_ips.items()
        )
        lease_elements = ", ".join(
            f"{m['source_ip']} . {m['dest_ip']} . {m['port']} timeout {max(1, int(m['expires_at'] - time.time()))}s"
            for m in self.dynamic_leases.values()
        )
        allowlist_lines = []
        for r in (allowlist_rules or []):
            if not r.get("enabled", True):
                continue
            ports_str = ", ".join(str(p) for p in r.get("ports", []))
            allowlist_lines.append(
                f"        # [{r['id']}] {r.get('name', '')} (min_trust={r.get('min_trust', 0)}, token={r.get('requires_ztna_token', False)})\n"
                f"        # {r['source_zone']} -> {r['dest_zone']} tcp dport {{ {ports_str} }} counter accept"
            )

        rules_block = "\n".join(allowlist_lines) if allowlist_lines else "        # (No custom allowlist overrides)"
        return (
            "table inet ztna_filter {\n"
            "    set dmz_zone     { type ipv4_addr; flags interval; elements = { 10.0.1.0/24 } }\n"
            "    set corp_zone    { type ipv4_addr; flags interval; elements = { 10.0.2.0/24 } }\n"
            "    set hr_zone      { type ipv4_addr; flags interval; elements = { 10.0.3.0/24 } }\n"
            "    set finance_zone { type ipv4_addr; flags interval; elements = { 10.0.4.0/24 } }\n"
            "    set admin_zone   { type ipv4_addr; flags interval; elements = { 10.0.5.0/24 } }\n"
            f"    set quarantined_ips {{ type ipv4_addr; flags timeout;{(f' elements = {{ {q_elements} }}') if q_elements else ''} }}\n"
            f"    set dynamic_ztna_leases {{ type ipv4_addr . ipv4_addr . inet_service; flags timeout;{(f' elements = {{ {lease_elements} }}') if lease_elements else ''} }}\n\n"
            "    chain inter_zone_allowlist {\n"
            f"{rules_block}\n"
            "    }\n\n"
            "    chain forward {\n"
            "        type filter hook forward priority filter; policy drop;\n"
            "        ct state established,related accept\n"
            f"        ip saddr @quarantined_ips log prefix \"[ZTNA-QUARANTINE-DROP] \" counter packets {self.counters['quarantine_drops']} drop\n"
            f"        ip saddr . ip daddr . tcp dport @dynamic_ztna_leases log prefix \"[ZTNA-ALLOW] PDP-LEASE: \" counter packets {self.counters['pdp_lease_packets']} accept\n"
            f"        jump inter_zone_allowlist # counter packets {self.counters['allowlist_pass_packets']}\n"
            f"        # Explicit lateral movement traps: counter packets {self.counters['lateral_block_drops']} drop\n"
            f"        log prefix \"[ZTNA-DEFAULT-DENY] \" counter packets {self.counters['default_deny_drops']} drop\n"
            "    }\n"
            "}"
        )

    def get_status(self, allowlist_rules: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        self._prune_expired()
        now = time.time()
        return {
            "engine": "Linux nftables (inet ztna_filter)",
            "mode": self.mode,
            "kernel_enforced": self.kernel_enforced,
            "default_policy": "DROP (Default-Deny)",
            "conf_path": self.conf_path,
            "last_sync": self.last_sync_ts,
            "counters": dict(self.counters),
            "quarantined_ips": [
                {**v, "ttl_remaining_sec": max(0, int(v["expires_at"] - now))}
                for v in self.quarantined_ips.values()
            ],
            "active_leases": [
                {**v, "ttl_remaining_sec": max(0, int(v["expires_at"] - now))}
                for v in self.dynamic_leases.values()
            ],
            "recent_firewall_logs": self.firewall_events[:30],
            "ruleset_preview": self.render_live_ruleset(allowlist_rules),
        }


nft_enforcer = NftablesEnforcer()
