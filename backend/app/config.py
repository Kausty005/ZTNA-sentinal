"""
Configuration and constants for Zero Trust Network Access (ZTNA) Controller.
"""
from typing import Dict, List, Any, Optional
import ipaddress
import logging
import os
import secrets
from urllib.parse import urlparse
import warnings

logger = logging.getLogger("ztna.config")

ZTNA_ENV = os.getenv("ZTNA_ENV", "development").strip().lower()
_PRODUCTION_ENVS = {"production", "prod"}
_SIMULATOR_ALLOWED_ENVS = {"development", "dev", "demo", "test", "testing"}
_BOOLEAN_TRUE_VALUES = {"1", "true", "yes", "on"}
_BOOLEAN_FALSE_VALUES = {"0", "false", "no", "off"}
_DEFAULT_DEV_CORS_ORIGINS = [
    "http://localhost:3050",
    "http://127.0.0.1:3050",
]
_INSECURE_PLACEHOLDER_SECRETS = {
    "ztna_super_secret_enterprise_key_2026_mark2",
    "changeme",
    "secret",
    "default",
    "dev-secret",
}
_MIN_JWT_SECRET_LENGTH = 32


def resolve_jwt_secret(
    secret: Optional[str] = None,
    env: Optional[str] = None,
) -> str:
    """Resolve the JWT signing secret safely for the active runtime environment."""
    resolved_env = (env if env is not None else os.getenv("ZTNA_ENV", ZTNA_ENV)).strip().lower()
    raw_secret = (secret if secret is not None else os.getenv("ZTNA_JWT_SECRET", "")).strip()
    is_prod = resolved_env in _PRODUCTION_ENVS

    if is_prod:
        if (
            not raw_secret
            or len(raw_secret) < _MIN_JWT_SECRET_LENGTH
            or raw_secret.lower() in _INSECURE_PLACEHOLDER_SECRETS
        ):
            raise RuntimeError(
                "ZTNA_JWT_SECRET must be set to a strong secret (>= 32 characters, non-placeholder) "
                "when ZTNA_ENV is set to production."
            )
        return raw_secret

    if raw_secret:
        if len(raw_secret) < _MIN_JWT_SECRET_LENGTH or raw_secret.lower() in _INSECURE_PLACEHOLDER_SECRETS:
            msg = (
                "ZTNA_JWT_SECRET uses a weak or known demo placeholder value; "
                "configure a unique >= 32 character secret before production deployment."
            )
            logger.warning(msg)
            warnings.warn(msg, UserWarning, stacklevel=2)
        return raw_secret

    ephemeral_secret = secrets.token_urlsafe(48)
    msg = (
        "ZTNA_JWT_SECRET is not set; generated an ephemeral development-only secret. "
        "All existing tokens will become invalid after a process restart."
    )
    logger.warning(msg)
    warnings.warn(msg, UserWarning, stacklevel=2)
    return ephemeral_secret


JWT_SECRET_KEY = resolve_jwt_secret()
JWT_ALGORITHM = "HS256"
JWT_ISSUER = os.getenv("ZTNA_JWT_ISSUER", "ztna-sentinel-idp")
JWT_AUDIENCE = os.getenv("ZTNA_JWT_AUDIENCE", "ztna-sentinel-api")
ACCESS_TOKEN_EXPIRE_MINUTES = 60
SESSION_IDLE_TIMEOUT_MINUTES = 30
SESSION_CLEANUP_RETENTION_SECONDS = 300
SESSION_DECAY_RATE_PER_MINUTE = 1.0  # Trust score drops 1 pt per minute without re-evaluation
MFA_TOTP_WINDOW = 1
MFA_GRACE_PERIOD_MINUTES = 15
WS_TICKET_TTL_SECONDS = 30


def resolve_simulator_enabled(
    enabled: Optional[str] = None,
    env: Optional[str] = None,
) -> bool:
    """
    Resolve ZTNA_ENABLE_SIMULATOR safely across environments.
    Always defaults to disabled, rejects invalid boolean strings, permits explicit
    enablement only in development/demo/test environments, and fails closed in production.
    """
    resolved_env = (env if env is not None else os.getenv("ZTNA_ENV", ZTNA_ENV)).strip().lower()
    raw_value = (enabled if enabled is not None else os.getenv("ZTNA_ENABLE_SIMULATOR", "")).strip()

    requested: Optional[bool] = None
    if raw_value:
        normalized = raw_value.lower()
        if normalized in _BOOLEAN_TRUE_VALUES:
            requested = True
        elif normalized in _BOOLEAN_FALSE_VALUES:
            requested = False
        else:
            raise ValueError(
                f"Invalid ZTNA_ENABLE_SIMULATOR value '{raw_value}'; expected a boolean ('true' or 'false')."
            )

    if resolved_env in _PRODUCTION_ENVS:
        if requested is True:
            msg = (
                "ZTNA_ENABLE_SIMULATOR=true ignored because ZTNA_ENV is production; "
                "failing closed with simulator disabled."
            )
            logger.warning(msg)
            warnings.warn(msg, UserWarning, stacklevel=2)
        return False

    if resolved_env not in _SIMULATOR_ALLOWED_ENVS:
        if requested is True:
            msg = (
                f"ZTNA_ENABLE_SIMULATOR=true ignored for unsupported environment '{resolved_env}'; "
                "failing closed with simulator disabled."
            )
            logger.warning(msg)
            warnings.warn(msg, UserWarning, stacklevel=2)
        return False

    return bool(requested)


def resolve_demo_mfa_bootstrap_enabled(
    enabled: Optional[str] = None,
    env: Optional[str] = None,
) -> bool:
    """
    Resolve ZTNA_BOOTSTRAP_DEMO_MFA safely across environments.
    Always defaults to disabled, fails closed in production and unknown envs,
    and permits bootstrap only in development/demo/test environments when opted in.
    """
    resolved_env = (env if env is not None else os.getenv("ZTNA_ENV", ZTNA_ENV)).strip().lower()
    raw_value = (enabled if enabled is not None else os.getenv("ZTNA_BOOTSTRAP_DEMO_MFA", "")).strip()

    requested: Optional[bool] = None
    if raw_value:
        normalized = raw_value.lower()
        if normalized in _BOOLEAN_TRUE_VALUES:
            requested = True
        elif normalized in _BOOLEAN_FALSE_VALUES:
            requested = False
        else:
            raise ValueError(
                f"Invalid ZTNA_BOOTSTRAP_DEMO_MFA value '{raw_value}'; expected a boolean ('true' or 'false')."
            )

    if resolved_env in _PRODUCTION_ENVS or resolved_env not in _SIMULATOR_ALLOWED_ENVS:
        if requested is True:
            msg = (
                f"ZTNA_BOOTSTRAP_DEMO_MFA=true ignored for environment '{resolved_env}'; "
                "failing closed with demo MFA bootstrap disabled."
            )
            logger.warning(msg)
            warnings.warn(msg, UserWarning, stacklevel=2)
        return False

    return bool(requested)


def resolve_trusted_proxy_networks(
    proxies: Optional[str] = None,
) -> List[ipaddress.IPv4Network | ipaddress.IPv6Network]:
    """
    Parse explicit validated IPv4/IPv6 addresses or CIDR networks for reverse proxies
    via ZTNA_TRUSTED_PROXY_IPS. Defaults to empty list and rejects wildcards/default routes.
    """
    raw_value = proxies if proxies is not None else os.getenv("ZTNA_TRUSTED_PROXY_IPS", "")
    if not isinstance(raw_value, str):
        raise ValueError("ZTNA_TRUSTED_PROXY_IPS must be a comma-separated string of IPs or CIDRs.")
    if not raw_value.strip():
        return []

    networks: List[ipaddress.IPv4Network | ipaddress.IPv6Network] = []
    for part in raw_value.split(","):
        cleaned = part.strip()
        if not cleaned:
            raise ValueError("ZTNA_TRUSTED_PROXY_IPS must not contain empty entries.")
        if "*" in cleaned:
            raise ValueError(f"Wildcard trusted proxy entry '{cleaned}' is not permitted.")
        net = ipaddress.ip_network(cleaned, strict=False)
        if net.prefixlen == 0:
            raise ValueError(f"Default-route trusted proxy '{cleaned}' is not permitted.")
        if net not in networks:
            networks.append(net)
    return networks


def _validate_cors_origin(origin: str) -> str:
    """Validate an explicit HTTP(S) CORS origin without wildcards, paths, or credentials."""
    cleaned = origin.strip()
    if not cleaned:
        raise ValueError("CORS origin entries must not be empty.")
    if "*" in cleaned:
        raise ValueError(f"Wildcard CORS origin '{cleaned}' is not permitted when credentials are enabled.")

    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported CORS origin scheme in '{cleaned}'; expected 'http' or 'https'.")
    if not parsed.netloc or not parsed.hostname:
        raise ValueError(f"CORS origin '{cleaned}' must include a valid host.")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError(f"CORS origin '{cleaned}' must not embed user credentials.")
    if parsed.path not in {"", "/"} or parsed.params or parsed.query or parsed.fragment:
        raise ValueError(f"CORS origin '{cleaned}' must not include a path, query, or fragment.")
    if parsed.path == "/":
        raise ValueError(f"CORS origin '{cleaned}' must not include a trailing slash.")

    # Force port range validation (ValueError on malformed or out-of-range ports)
    _ = parsed.port
    return f"{parsed.scheme}://{parsed.netloc}"


def resolve_cors_origins(
    origins: Optional[str] = None,
    env: Optional[str] = None,
) -> List[str]:
    """
    Resolve explicit CORS allowlist origins from ZTNA_CORS_ORIGINS.
    Defaults to local dashboard origins in non-production and an empty allowlist in production.
    """
    resolved_env = (env if env is not None else os.getenv("ZTNA_ENV", ZTNA_ENV)).strip().lower()
    raw_origins = origins if origins is not None else os.getenv("ZTNA_CORS_ORIGINS", "")

    if not isinstance(raw_origins, str):
        raise ValueError("ZTNA_CORS_ORIGINS must be a comma-separated string of origins.")

    if not raw_origins.strip():
        if resolved_env in _PRODUCTION_ENVS:
            return []
        return list(_DEFAULT_DEV_CORS_ORIGINS)

    validated: List[str] = []
    for part in raw_origins.split(","):
        if not part.strip():
            raise ValueError("ZTNA_CORS_ORIGINS must not contain empty origin entries.")
        origin = _validate_cors_origin(part)
        if origin not in validated:
            validated.append(origin)
    return validated


ZTNA_ENABLE_SIMULATOR = resolve_simulator_enabled()
ZTNA_BOOTSTRAP_DEMO_MFA = resolve_demo_mfa_bootstrap_enabled()
ZTNA_TRUSTED_PROXY_NETWORKS = resolve_trusted_proxy_networks()
CORS_ALLOWED_ORIGINS = resolve_cors_origins()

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
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["DMZ_PUBLIC", "USER_CORPORATE", "HR_ZONE", "FINANCE_ZONE", "ADMIN_CORE"],
        "min_trust": 20,
        "required_roles": ["*"],
        "require_mfa": False,
        "require_compliant_device": False,
        "sensitivity": "PUBLIC",
        "protected": True,
        "description": "Public enterprise blog & company news"
    },
    {
        "id": "POL-002",
        "resource": "/api/protected/hr/directory",
        "zone": "HR_ZONE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "HR_ZONE", "FINANCE_ZONE", "ADMIN_CORE"],
        "min_trust": 60,
        "required_roles": ["EMPLOYEE", "HR", "ADMIN"],
        "require_mfa": False,
        "require_compliant_device": True,
        "sensitivity": "INTERNAL",
        "protected": True,
        "description": "Internal employee contacts & org chart"
    },
    {
        "id": "POL-003",
        "resource": "/api/protected/hr/payroll",
        "zone": "HR_ZONE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "HR_ZONE", "ADMIN_CORE"],
        "min_trust": 75,
        "required_roles": ["HR", "ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "RESTRICTED",
        "protected": True,
        "description": "Employee salary records, bank details & tax forms"
    },
    {
        "id": "POL-004",
        "resource": "/api/protected/finance/accounts",
        "zone": "FINANCE_ZONE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "FINANCE_ZONE", "ADMIN_CORE"],
        "min_trust": 80,
        "required_roles": ["FINANCE", "ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Corporate cash balance & ledger summaries"
    },
    {
        "id": "POL-005",
        "resource": "/api/protected/finance/transfer",
        "zone": "FINANCE_ZONE",
        "effect": "ALLOW",
        "allowed_actions": ["POST"],
        "allowed_source_zones": ["USER_CORPORATE", "FINANCE_ZONE", "ADMIN_CORE"],
        "min_trust": 88,
        "required_roles": ["FINANCE", "ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CRITICAL",
        "protected": True,
        "description": "Wire transfer dispatch & capital disbursement"
    },
    {
        "id": "POL-006",
        "resource": "/api/protected/admin/cluster-health",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "protected": True,
        "description": "Kubernetes cluster nodes, secret manager & root vault"
    },
    {
        "id": "POL-ADM-001",
        "resource": "/api/policies",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET", "POST"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "protected": True,
        "description": "Zero Trust ABAC policy listing and creation"
    },
    {
        "id": "POL-ADM-002",
        "resource": "/api/policies/*",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["PUT", "DELETE"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "protected": True,
        "description": "Zero Trust ABAC policy modification and deletion"
    },
    {
        "id": "POL-ADM-003",
        "resource": "/api/auth/sessions",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "protected": True,
        "description": "Administrative session monitoring and audit inspection"
    },
    {
        "id": "POL-ADM-004",
        "resource": "/api/auth/users",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "protected": True,
        "description": "Administrative enterprise user directory access"
    },
    {
        "id": "POL-USR-001",
        "resource": "/api/auth/me",
        "zone": "USER_CORPORATE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "HR_ZONE", "FINANCE_ZONE", "ADMIN_CORE"],
        "min_trust": 50,
        "required_roles": ["EMPLOYEE", "HR", "FINANCE", "ADMIN"],
        "require_mfa": False,
        "require_compliant_device": True,
        "sensitivity": "INTERNAL",
        "protected": True,
        "description": "Authenticated user self-service profile endpoint"
    },
    {
        "id": "POL-NET-001",
        "resource": "/api/network/zones",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 80,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Read-only micro-segmentation network zone topology inspection"
    },
    {
        "id": "POL-NET-002",
        "resource": "/api/network/flows",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 80,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Read-only micro-segmentation traffic flow telemetry"
    },
    {
        "id": "POL-SIEM-001",
        "resource": "/api/siem/alerts",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 80,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Read-only SIEM security alerts feed"
    },
    {
        "id": "POL-SIEM-002",
        "resource": "/api/siem/quarantined",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 80,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Read-only SIEM quarantined IP and device listing"
    },
    {
        "id": "POL-SIEM-003",
        "resource": "/api/siem/clear-quarantine",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["POST"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "protected": True,
        "description": "State-changing administrative clearance of SIEM IP or device quarantine"
    },
    {
        "id": "POL-SIM-001",
        "resource": "/api/simulator/run/*",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["POST"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "allow_prefix": True,
        "protected": True,
        "description": "State-changing execution of Zero Trust security simulation scenarios"
    },
    {
        "id": "POL-SIM-002",
        "resource": "/api/network/simulate-flow",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["POST"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "TOP_SECRET",
        "protected": True,
        "description": "State-changing simulated micro-segmentation flow test"
    },
    {
        "id": "POL-AUD-001",
        "resource": "/api/audit/logs",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 85,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Administrative Zero Trust audit log stream access"
    },
    {
        "id": "POL-REP-001",
        "resource": "/api/reports/nist",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 85,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "NIST SP 800-207 compliance report generation"
    },
    {
        "id": "POL-REP-002",
        "resource": "/api/reports/logs/csv",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 90,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CRITICAL",
        "protected": True,
        "description": "Bulk CSV export of Zero Trust security audit logs"
    },
    {
        "id": "POL-TEL-001",
        "resource": "/api/telemetry/stats",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 80,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Read-only SOC telemetry summary metrics"
    },
    {
        "id": "POL-WS-001",
        "resource": "/ws/telemetry",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["GET"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 85,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Real-time SOC telemetry WebSocket connection"
    },
    {
        "id": "POL-WS-TICKET-001",
        "resource": "/api/auth/ws-ticket",
        "zone": "ADMIN_CORE",
        "effect": "ALLOW",
        "allowed_actions": ["POST"],
        "allowed_source_zones": ["USER_CORPORATE", "ADMIN_CORE"],
        "min_trust": 85,
        "required_roles": ["ADMIN"],
        "require_mfa": True,
        "require_compliant_device": True,
        "sensitivity": "CONFIDENTIAL",
        "protected": True,
        "description": "Single-use short-lived WebSocket authentication ticket issuance"
    }
]

SYSTEM_PROTECTED_POLICY_IDS = {pol["id"] for pol in RESOURCE_POLICIES if pol.get("protected")}
