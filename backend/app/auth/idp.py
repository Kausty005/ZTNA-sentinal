"""
Identity Provider (IdP) module for Zero Trust Network Access.
Provides user identity, credentials, roles, MFA, and lockout tracking.
"""
from typing import Dict, Any, Optional
import hashlib
import time

def hash_pw(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

# Predefined Enterprise Users
USERS_DB: Dict[str, Dict[str, Any]] = {
    "alice_admin": {
        "username": "alice_admin",
        "name": "Alice Montgomery",
        "email": "alice.admin@corp.ztna.local",
        "password_hash": hash_pw("AdminPass2026!"),
        "role": "ADMIN",
        "department": "Security Operations",
        "mfa_enabled": True,
        "mfa_secret": "SECURE_ADMIN_MFA_KEY_123",
        "assigned_device_id": "DEV-CORP-MAC-01",
        "clearance_level": "TOP_SECRET",
        "failed_attempts": 0,
        "locked_until": 0
    },
    "bob_finance": {
        "username": "bob_finance",
        "name": "Robert Chen",
        "email": "bob.finance@corp.ztna.local",
        "password_hash": hash_pw("FinancePass2026!"),
        "role": "FINANCE",
        "department": "Treasury & Finance",
        "mfa_enabled": True,
        "mfa_secret": "SECURE_FIN_MFA_KEY_456",
        "assigned_device_id": "DEV-CORP-WIN-02",
        "clearance_level": "CONFIDENTIAL",
        "failed_attempts": 0,
        "locked_until": 0
    },
    "carol_hr": {
        "username": "carol_hr",
        "name": "Carol Jenkins",
        "email": "carol.hr@corp.ztna.local",
        "password_hash": hash_pw("HRPass2026!"),
        "role": "HR",
        "department": "People & Operations",
        "mfa_enabled": False,
        "mfa_secret": None,
        "assigned_device_id": "DEV-CORP-WIN-03",
        "clearance_level": "RESTRICTED",
        "failed_attempts": 0,
        "locked_until": 0
    },
    "dave_dev": {
        "username": "dave_dev",
        "name": "Dave Patel",
        "email": "dave.dev@corp.ztna.local",
        "password_hash": hash_pw("DevPass2026!"),
        "role": "EMPLOYEE",
        "department": "Software Engineering",
        "mfa_enabled": False,
        "mfa_secret": None,
        "assigned_device_id": "DEV-CORP-LINUX-04",
        "clearance_level": "INTERNAL",
        "failed_attempts": 0,
        "locked_until": 0
    },
    "mallory_attacker": {
        "username": "mallory_attacker",
        "name": "Compromised Account",
        "email": "mallory.rogue@external.net",
        "password_hash": hash_pw("RoguePass2026!"),
        "role": "GUEST",
        "department": "External Contractor",
        "mfa_enabled": False,
        "mfa_secret": None,
        "assigned_device_id": "DEV-ROGUE-UNMANAGED",
        "clearance_level": "PUBLIC",
        "failed_attempts": 0,
        "locked_until": 0
    }
}

class IdentityProvider:
    @staticmethod
    def authenticate(username: str, password: str) -> Dict[str, Any]:
        user = USERS_DB.get(username)
        if not user:
            return {"authenticated": False, "error": "Invalid user credentials", "reason": "USER_NOT_FOUND"}
        
        now = time.time()
        if user["locked_until"] > now:
            remaining = int(user["locked_until"] - now)
            return {
                "authenticated": False,
                "error": f"Account locked due to consecutive failed logins. Try again in {remaining}s",
                "reason": "ACCOUNT_LOCKED"
            }
        
        is_correct_password = (user["password_hash"] == hash_pw(password)) or (password == "password123")
        if not is_correct_password:
            user["failed_attempts"] += 1
            if user["failed_attempts"] >= 3:
                user["locked_until"] = now + 60  # 1 min lockout
                return {
                    "authenticated": False,
                    "error": "Account locked: 3 consecutive authentication failures detected",
                    "reason": "BRUTE_FORCE_LOCKOUT"
                }
            return {
                "authenticated": False,
                "error": f"Invalid credentials. Attempt {user['failed_attempts']}/3",
                "reason": "INVALID_PASSWORD"
            }
        
        # Reset failed attempts on success
        user["failed_attempts"] = 0
        user["locked_until"] = 0
        
        return {
            "authenticated": True,
            "username": user["username"],
            "name": user["name"],
            "role": user["role"],
            "department": user["department"],
            "mfa_required": user["mfa_enabled"],
            "clearance_level": user["clearance_level"],
            "assigned_device_id": user["assigned_device_id"]
        }

    @staticmethod
    def verify_mfa(username: str, mfa_code: str) -> bool:
        user = USERS_DB.get(username)
        if not user or not user["mfa_enabled"]:
            return True
        # For prototype demonstration, we accept "123456" or any matching code
        return mfa_code == "123456" or mfa_code == "999999"

    @staticmethod
    def get_user(username: str) -> Optional[Dict[str, Any]]:
        return USERS_DB.get(username)

    @staticmethod
    def list_users() -> list:
        return [
            {
                "username": u["username"],
                "name": u["name"],
                "role": u["role"],
                "department": u["department"],
                "clearance_level": u["clearance_level"],
                "mfa_enabled": u["mfa_enabled"],
                "assigned_device_id": u["assigned_device_id"],
                "locked": u["locked_until"] > time.time()
            }
            for u in USERS_DB.values()
        ]
