"""
Configuration and constants for Zero Trust Network Access (ZTNA) Controller.
"""
from typing import Dict, List, Any
import os

JWT_SECRET_KEY = os.getenv("ZTNA_JWT_SECRET", "ztna_super_secret_enterprise_key_2026_mark2")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
SESSION_DECAY_RATE_PER_MINUTE = 1.0  # Trust score drops 1 pt per minute without re-evaluation

# Micro-segmentation Network Zone Definitions
NETWORK_ZONES: Dict[str, Dict[str, Any]] = {
    "DMZ_PUBLIC": {
        "id": "DMZ_PUBLIC",
        "name": "Public / Edge DMZ",
        "subnet": "10.0.1.0/24",
        "trust_level": 1,
        "description": "Public ingress, external portal, non-sensitive landing zone",
        "color": "#38bdf8"
    },
    "USER_CORPORATE": {
        "id": "USER_CORPORATE",
        "name": "Corporate Workstations",
        "subnet": "10.0.2.0/24",
        "trust_level": 2,
        "description": "Standard employee laptops, mobile endpoints, VPN users",
        "color": "#818cf8"
    },
    "HR_ZONE": {
        "id": "HR_ZONE",
        "name": "Human Resources & Payroll",
        "subnet": "10.0.3.0/24",
        "trust_level": 3,
        "description": "Employee database, performance reviews, internal hiring portal",
        "color": "#34d399"
    },
    "FINANCE_ZONE": {
        "id": "FINANCE_ZONE",
        "name": "Treasury & Financial Core",
        "subnet": "10.0.4.0/24",
        "trust_level": 4,
        "description": "Banking transactions, general ledger, wire authorization systems",
        "color": "#fbbf24"
    },
    "ADMIN_CORE": {
        "id": "ADMIN_CORE",
        "name": "Cloud Infra & Security Core",
        "subnet": "10.0.5.0/24",
        "trust_level": 5,
        "description": "Kubernetes cluster, SIEM telemetry, Root CA, identity database",
        "color": "#f87171"
    }
}

# Trust Score Thresholds
TRUST_THRESHOLDS = {
    "EXCELLENT": 85,    # Full access to Tier 4/5 resources
    "ACCEPTABLE": 65,   # Access to Tier 2/3 resources
    "PROBATION": 50,    # Requires Step-Up MFA or limited read-only
    "DENY": 40          # Block all internal access
}

# Default Resource Sensitivity Mapping
RESOURCE_POLICIES: List[Dict[str, Any]] = [
    {
        "id": "POL-001",
        "resource": "/api/public/announcements",
        "zone": "DMZ_PUBLIC",
        "min_trust": 20,
        "required_roles": ["*"],
        "require_mfa": False,
        "require_compliant_device": False,
        "sensitivity": "PUBLIC",
        "description": "Public enterprise blog & company news"
    },
    {
        "id": "POL-002",
        "resource": "/api/protected/hr/directory",
        "zone": "HR_ZONE",
        "min_trust": 60,
        "required_roles": ["EMPLOYEE", "HR", "ADMIN"],
        "require_mfa": False,
        "require_compliant_device": True,
        "sensitivity": "INTERNAL",
        "description": "Internal employee contacts & org chart"
    },
    {
        "id": "POL-003",
        "resource": "/api/protected/hr/payroll",
        "zone": "HR_ZONE",
        "min_trust": 75,
        "required_roles": ["HR", "ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "RESTRICTED",
        "description": "Employee salary records, bank details & tax forms"
    },
    {
        "id": "POL-004",
        "resource": "/api/protected/finance/accounts",
        "zone": "FINANCE_ZONE",
        "min_trust": 80,
        "required_roles": ["FINANCE", "ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "description": "Corporate cash balance & ledger summaries"
    },
    {
        "id": "POL-005",
        "resource": "/api/protected/finance/transfer",
        "zone": "FINANCE_ZONE",
        "min_trust": 88,
        "required_roles": ["FINANCE", "ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CRITICAL",
        "description": "Wire transfer dispatch & capital disbursement"
    },
    {
        "id": "POL-006",
        "resource": "/api/protected/admin/cluster-health",
        "zone": "ADMIN_CORE",
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "description": "Kubernetes cluster nodes, secret manager & root vault"
    }
]
