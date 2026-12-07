"""
Simulated Protected Enterprise Workloads / Microservices.
These endpoints represent tier-differentiated assets gated by the ZTNA Policy Enforcement Point.
"""
from typing import Dict, Any, List

# Enterprise Mock Datasets
HR_EMPLOYEE_DIRECTORY: List[Dict[str, Any]] = [
    {"id": "EMP-101", "name": "Alice Montgomery", "dept": "Security Operations", "title": "Chief Information Security Officer"},
    {"id": "EMP-102", "name": "Robert Chen", "dept": "Treasury", "title": "VP Financial Controller"},
    {"id": "EMP-103", "name": "Carol Jenkins", "dept": "People Ops", "title": "HR Director"},
    {"id": "EMP-104", "name": "Dave Patel", "dept": "Engineering", "title": "Lead Platform Engineer"}
]

HR_PAYROLL_RECORDS: List[Dict[str, Any]] = [
    {"emp_id": "EMP-101", "name": "Alice Montgomery", "salary_tier": "T7", "disbursement": "$24,500/mo", "tax_status": "Exempt"},
    {"emp_id": "EMP-102", "name": "Robert Chen", "salary_tier": "T7", "disbursement": "$22,000/mo", "tax_status": "Standard"},
    {"emp_id": "EMP-103", "name": "Carol Jenkins", "salary_tier": "T5", "disbursement": "$15,800/mo", "tax_status": "Standard"},
    {"emp_id": "EMP-104", "name": "Dave Patel", "salary_tier": "T5", "disbursement": "$16,200/mo", "tax_status": "Standard"}
]

FINANCIAL_ACCOUNTS: List[Dict[str, Any]] = [
    {"account_number": "CORP-OPERATING-8801", "institution": "JPMorgan Chase", "balance": "$14,850,200.00", "currency": "USD"},
    {"account_number": "CORP-PAYROLL-9923", "institution": "Citigroup", "balance": "$3,250,000.00", "currency": "USD"},
    {"account_number": "CORP-TREASURY-0012", "institution": "Federal Reserve Custody", "balance": "$45,000,000.00", "currency": "USD"}
]

K8S_INFRASTRUCTURE_NODES: List[Dict[str, Any]] = [
    {"node_id": "node-us-east-core-01", "role": "ControlPlane", "status": "Ready", "cpu_utilization": "42%", "secrets_mounted": 84},
    {"node_id": "node-us-east-worker-02", "role": "Worker-Finance", "status": "Ready", "cpu_utilization": "68%", "secrets_mounted": 32},
    {"node_id": "node-us-east-worker-03", "role": "Worker-HR", "status": "Ready", "cpu_utilization": "29%", "secrets_mounted": 14}
]

PUBLIC_ANNOUNCEMENTS: List[Dict[str, Any]] = [
    {"id": "ANN-1", "date": "2026-09-25", "title": "Zero Trust Network Access Framework Deployed Company-Wide", "summary": "Full micro-segmentation and continuous posture verification active."},
    {"id": "ANN-2", "date": "2026-09-20", "title": "Scheduled Infrastructure Maintenance Window", "summary": "East coast regional microservices underwent routine zero-trust cert rotation."}
]
