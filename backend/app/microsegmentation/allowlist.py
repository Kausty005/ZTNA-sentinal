"""
Inter-Zone Traffic Allowlist Manager (Default-Deny Architecture).
Loads zone allowlists from network/configs/allowlist.json and maintains
the live 5x5 micro-segmentation access matrix.
"""
from typing import Dict, Any, List, Optional
import json
import os
import time
from ..config import NETWORK_ZONES


DEFAULT_ALLOWLIST_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..", "network", "configs", "allowlist.json")
)

BUILTIN_DEFAULT_RULES: List[Dict[str, Any]] = [
    {
        "id": "AL-001",
        "name": "DMZ Public Egress & Portal",
        "source_zone": "*",
        "dest_zone": "DMZ_PUBLIC",
        "protocol": "TCP",
        "ports": [80, 443, 3050, 8000, 8090],
        "requires_ztna_token": False,
        "min_trust": 0,
        "allowed_roles": ["*"],
        "enabled": True,
        "description": "Permits controlled access to public DMZ ingress and SOC dashboard endpoints",
    },
    {
        "id": "AL-002",
        "name": "Brokered Corporate to HR Zone",
        "source_zone": "USER_CORPORATE",
        "dest_zone": "HR_ZONE",
        "protocol": "TCP",
        "ports": [443, 8000, 8090],
        "requires_ztna_token": True,
        "min_trust": 60,
        "allowed_roles": ["EMPLOYEE", "HR", "ADMIN"],
        "enabled": True,
        "description": "Allows brokered ZTNA HTTPS/API traffic to HR directory and payroll services",
    },
    {
        "id": "AL-003",
        "name": "Brokered Corporate to Finance Zone",
        "source_zone": "USER_CORPORATE",
        "dest_zone": "FINANCE_ZONE",
        "protocol": "TCP",
        "ports": [443, 8000, 8090],
        "requires_ztna_token": True,
        "min_trust": 80,
        "allowed_roles": ["FINANCE", "ADMIN"],
        "enabled": True,
        "description": "Allows high-trust Finance/Admin sessions to reach Treasury APIs; blocks direct DB ports",
    },
    {
        "id": "AL-004",
        "name": "Brokered Corporate to Admin Core",
        "source_zone": "USER_CORPORATE",
        "dest_zone": "ADMIN_CORE",
        "protocol": "TCP",
        "ports": [443, 8000, 8090],
        "requires_ztna_token": True,
        "min_trust": 90,
        "allowed_roles": ["ADMIN"],
        "enabled": True,
        "description": "Allows verified SecOps Admin sessions to reach Admin Core control plane",
    },
]


class AllowlistManager:
    def __init__(self, config_path: str = DEFAULT_ALLOWLIST_PATH):
        self.config_path = config_path
        self.rules: List[Dict[str, Any]] = []
        self.reload()

    def reload(self) -> None:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                    self.rules = data.get("rules", list(BUILTIN_DEFAULT_RULES))
                    return
            except Exception:
                pass
        self.rules = [dict(r) for r in BUILTIN_DEFAULT_RULES]

    def list_rules(self) -> List[Dict[str, Any]]:
        return self.rules

    def add_or_update_rule(self, rule_data: Dict[str, Any]) -> Dict[str, Any]:
        rule_id = rule_data.get("id") or f"AL-{int(time.time() * 100) % 900 + 100}"
        normalized = {
            "id": rule_id,
            "name": rule_data.get("name", f"{rule_data.get('source_zone', '*')} -> {rule_data.get('dest_zone', '*')}"),
            "source_zone": rule_data.get("source_zone", "USER_CORPORATE"),
            "dest_zone": rule_data.get("dest_zone", "HR_ZONE"),
            "protocol": str(rule_data.get("protocol", "TCP")).upper(),
            "ports": [int(p) for p in rule_data.get("ports", [443])],
            "requires_ztna_token": bool(rule_data.get("requires_ztna_token", True)),
            "min_trust": float(rule_data.get("min_trust", 70)),
            "allowed_roles": list(rule_data.get("allowed_roles", ["ADMIN"])),
            "enabled": bool(rule_data.get("enabled", True)),
            "description": rule_data.get("description", "Custom inter-zone allowlist rule"),
        }

        for idx, existing in enumerate(self.rules):
            if existing["id"] == rule_id:
                self.rules[idx] = normalized
                return normalized

        self.rules.append(normalized)
        return normalized

    def toggle_rule(self, rule_id: str, enabled: Optional[bool] = None) -> Optional[Dict[str, Any]]:
        for rule in self.rules:
            if rule["id"] == rule_id:
                rule["enabled"] = (not rule.get("enabled", True)) if enabled is None else bool(enabled)
                return rule
        return None

    def delete_rule(self, rule_id: str) -> bool:
        before = len(self.rules)
        self.rules = [r for r in self.rules if r["id"] != rule_id]
        return len(self.rules) < before

    def match_flow(
        self,
        source_zone: str,
        dest_zone: str,
        port: int,
        protocol: str = "TCP",
    ) -> Optional[Dict[str, Any]]:
        """Find highest-specificity enabled allowlist rule matching (src, dst, port, proto)."""
        proto = protocol.upper()
        candidates: List[tuple[int, Dict[str, Any]]] = []
        for rule in self.rules:
            if not rule.get("enabled", True):
                continue
            src_match = rule["source_zone"] == source_zone or rule["source_zone"] == "*"
            dst_match = rule["dest_zone"] == dest_zone or rule["dest_zone"] == "*"
            proto_match = rule.get("protocol", "TCP").upper() in (proto, "*")
            port_match = int(port) in [int(p) for p in rule.get("ports", [])] or not rule.get("ports")
            if src_match and dst_match and proto_match and port_match:
                specificity = (2 if rule["source_zone"] != "*" else 0) + (2 if rule["dest_zone"] != "*" else 0)
                candidates.append((specificity, rule))

        if not candidates:
            return None
        candidates.sort(key=lambda item: item[0], reverse=True)
        return candidates[0][1]

    def get_zone_matrix(self) -> Dict[str, Any]:
        """Build the 5x5 inter-zone default-deny / allowlist posture matrix."""
        zone_ids = list(NETWORK_ZONES.keys())
        matrix: Dict[str, Dict[str, Dict[str, Any]]] = {}
        for src in zone_ids:
            matrix[src] = {}
            for dst in zone_ids:
                matching = [
                    r for r in self.rules
                    if r.get("enabled", True)
                    and (r["source_zone"] == src or r["source_zone"] == "*")
                    and (r["dest_zone"] == dst or r["dest_zone"] == "*")
                ]
                if not matching:
                    matrix[src][dst] = {
                        "posture": "DEFAULT_DENY",
                        "rule_id": None,
                        "ports": [],
                        "min_trust": None,
                        "requires_token": True,
                        "roles": [],
                    }
                else:
                    # Pick most specific rule
                    matching.sort(
                        key=lambda r: (2 if r["source_zone"] != "*" else 0) + (2 if r["dest_zone"] != "*" else 0),
                        reverse=True,
                    )
                    best = matching[0]
                    if src == dst:
                        posture = "INTRA_ZONE"
                    elif not best.get("requires_ztna_token", True):
                        posture = "ALLOW_PUBLIC"
                    else:
                        posture = "BROKERED_ZTNA"
                    matrix[src][dst] = {
                        "posture": posture,
                        "rule_id": best["id"],
                        "ports": best.get("ports", []),
                        "min_trust": best.get("min_trust", 0),
                        "requires_token": best.get("requires_ztna_token", True),
                        "roles": best.get("allowed_roles", []),
                    }
        return {"zones": zone_ids, "matrix": matrix}


allowlist_manager = AllowlistManager()
