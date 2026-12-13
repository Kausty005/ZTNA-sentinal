# ZTNA Sentinel — Enterprise Zero Trust Network Access Platform
> Built strictly adhering to the **NIST SP 800-207 Zero Trust Architecture (ZTA)** standard with **Linux `nftables` Software-Defined Micro-Segmentation**.

---

## 🎯 Executive Summary & Research Foundation

Traditional perimeter-based enterprise cybersecurity operates on the flawed assumption that any user or device inside the corporate firewall or VPN can be inherently trusted. This model fails catastrophically against:
1. **Insider Threats & Compromised Credentials**: Once initial network access is breached, attackers roam laterally without friction.
2. **Static One-Time Authentication**: Authenticating once at 9:00 AM does not evaluate whether an endpoint becomes infected with malware or compromised at 9:30 AM.
3. **Flat Network Topologies**: Lack of micro-segmentation enables unauthorized lateral traversal across sensitive databases (e.g. Finance, Core Admin, HR).

**ZTNA Sentinel** replaces perimeter security with an end-to-end Zero Trust security framework:
- **Continuous Authentication & Dynamic Trust Scoring**: Replaces static session lifetimes with continuous, multi-factor evaluation ($T \in [0, 100]$) factoring in user identity, endpoint hygiene/posture, location, and continuous time-decay.
- **Software-Defined Micro-Segmentation**: Partitions enterprise resources into 5 virtualized security tiers, blocking direct East-West lateral movement at layer 7.
- **SIEM Threat Anomaly Detection**: Real-time detection of brute-force attacks, impossible travel velocity anomalies, and endpoint tampering with automated quarantine.
- **Next-Gen SOC Monitoring Dashboard**: Interactive cybersecurity operations dashboard with live WebSocket telemetry, animated topology map, and one-click attack simulation.

---

## 🏗️ System Architecture & Zero Trust Components

```
+-----------------------------------------------------------------------------------------+
|                                    ZTNA SENTINEL PLATFORM                               |
+-----------------------------------------------------------------------------------------+
|                                                                                         |
|  [ Endpoints / Users ]          [ ZTNA Controller (PDP / PEP) ]      [ Protected Zones] |
|                                                                                         |
|  +--------------------+        +------------------------------+     +-----------------+ |
|  | Alice (SecOps/Adm) |        | Policy Decision Point (PDP)  |     | Tier 1: DMZ     | |
|  | Bob (Treasury/Fin) |------->| - ABAC Engine & Policies     |---->| (10.0.1.0/24)   | |
|  | Carol (HR Ops)     |        | - NIST SP 800-207 Rules      |     +-----------------+ |
|  | Dave (Engineering) |        +------------------------------+     | Tier 2: Corp    | |
|  +--------------------+                       |                     | (10.0.2.0/24)   | |
|            |                                  v                     +-----------------+ |
|            v                   +------------------------------+     | Tier 3: HR Zone | |
|  +--------------------+        | Dynamic Trust Scoring Engine |     | (10.0.3.0/24)   | |
|  | Device Posture     |        | - Identity & Roles (+25)     |     +-----------------+ |
|  | Telemetry Agent    |------->| - Posture Hygiene (+35)      |     | Tier 4: Finance | |
|  | - BitLocker / EDR  |        | - Network & Location (+20)   |     | (10.0.4.0/24)   | |
|  | - Firewall / MDM   |        | - Continuous Decay (-1/min)  |     +-----------------+ |
|  +--------------------+        | - Anomaly Penalties (-40/-50)|     | Tier 5: Admin   | |
|                                +------------------------------+     | (10.0.5.0/24)   | |
|                                               |                     +-----------------+ |
|                                               v                                         |
|  +------------------------------------------------------------------------------------+ |
|  | Micro-Segmentation PEP Gateway: Blocks East-West Lateral Traversal Without Tokens | |
|  +------------------------------------------------------------------------------------+ |
|                                               |                                         |
|                                               v                                         |
|  +------------------------------------------------------------------------------------+ |
|  | SIEM Anomaly Engine: Brute Force, Impossible Travel, Device Tampering, Quarantine  | |
|  +------------------------------------------------------------------------------------+ |
|                                               | (WebSocket Live Push)                   |
|                                               v                                         |
|  +------------------------------------------------------------------------------------+ |
|  | Next-Gen React Cyber SOC Dashboard: Topology Map, Live Audit, Simulator, Reports   | |
|  +------------------------------------------------------------------------------------+ |
+-----------------------------------------------------------------------------------------+
```

---

## ⚡ Quick Start — Run Locally

### Dedicated Ports:
- **SOC Admin Dashboard**: `http://localhost:3050`
- **ZTNA Controller & PDP API**: `http://localhost:8090`
- **Interactive Swagger Docs**: `http://localhost:8090/docs`
- **Telemetry WebSocket**: `ws://localhost:8090/ws/telemetry`

### Method 1: 1-Click Launch (Windows)
Double-click `run-local.bat` or run:
```powershell
.\run-local.bat
```
*(Or in PowerShell: `.\run-local.ps1`)*

This launches:
1. Python FastAPI Backend on port `8090`
2. SOC Dashboard Server on port `3050`
3. Automatically opens your browser to `http://localhost:3050`
4. Runs the automated test suite

### Method 2: Manual Terminal Commands
```powershell
# Terminal 1: Backend
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8090

# Terminal 2: Dashboard
cd dashboard
node server.js
```

### Method 3: Docker Compose
```powershell
docker compose up -d
```

---

## 🧪 Validating Core Zero Trust & Micro-Segmentation Scenarios

Automated CLI validation suites verify all Zero Trust and Linux `nftables` micro-segmentation requirements end-to-end:
```powershell
python test-scenarios.py
python test-microsegmentation.py
```

### The 6 Interactive Demo Scenarios (Available in the Dashboard Simulator):

| # | Scenario Name | Attack / Access Vector | Zero Trust Defense Mechanism | Expected Decision |
|---|---|---|---|---|
| **1** | **Legitimate Enterprise Access** | Compliant workstation (`DEV-CORP-WIN-02`), Bob (Finance) accesses `/api/protected/finance/accounts` | Identity verified + Full disk encryption + Active EDR + Compliant MDM | **`ALLOW`** (Trust Score: ~88). Packet forwarded to Finance Zone. |
| **2** | **Continuous Verification & Trust Decay** | Active session left idle for 30 minutes; then requests high-value wire transfer | Continuous trust scoring applies time decay penalty (-30 pts). Trust drops below required threshold of 88. | **`STEP-UP MFA` / `DENY`**. Requires secondary verification to re-elevate trust. |
| **3** | **Lateral Movement Breach Attempt** | Attacker compromises workstation (`10.0.2.199`) and attempts direct lateral port traversal into Finance DB (`10.0.4.15:5432`) | Software-Defined Micro-Segmentation blocks unbrokered packet; SIEM logs Critical incident. | **`BLOCKED_LATERAL_BREACH`**. Packet dropped, route blackholed. |
| **4** | **Device Posture Degradation** | Antivirus/EDR agent stopped or rootkit detected on endpoint mid-session | Continuous posture evaluation drops posture score to 35, penalizing trust score. | **`QUARANTINE` / `DENY`**. Active session revoked immediately. |
| **5** | **Brute Force Credential Flood** | Automated password guessing flood (4 rapid failed attempts) against Alice Admin | SIEM threat detector triggers lockout and adds attacker IP to automated quarantine firewall. | **`BRUTE_FORCE_LOCKOUT`**. IP Quarantined. |
| **6** | **Impossible Travel Anomaly** | User authenticates in New York, then 2 minutes later attempts access from Tokyo, Japan (>5,000 km/h) | SIEM velocity detector flags physical impossibility, applies -50 pt trust penalty. | **`STEP-UP MFA` / `QUARANTINE`**. Access halted. |

---

## 📊 Dashboard Modules & Features

1. **SOC Live Overview**:
   - Real-time KPIs (Total Requests, Blocked Attacks, Avg Dynamic Trust, Active Micro-Perimeters).
   - Live Scrolling Audit Trail with decision badges (`ALLOW`, `DENY`, `STEP-UP MFA`, `QUARANTINE`).
   - Active SIEM Threat Telemetry panel with one-click quarantine lifting.
2. **Micro-Segmentation Network Topology**:
   - Visual map of the 5 security tiers (Edge DMZ, Workstations, HR, Finance, Admin Core).
   - Interactive inter-zone packet injector with real-time inspection table.
3. **Continuous Authentication & Posture Assessment**:
   - Live authenticated sessions list with real-time trust decay countdown.
   - Endpoint posture checklist (Disk encryption, EDR, Host Firewall, MDM).
   - Interactive Step-Up MFA challenge verification (RFC 6238 6-digit TOTP; dev runners bootstrap ephemeral secrets via `ZTNA_BOOTSTRAP_DEMO_MFA=true`).
4. **Interactive Attack & Access Simulator**:
   - One-click trigger for all 10 security & UEBA evaluation scenarios with live JSON telemetry output.
5. **Zero Trust Policy Engine (ABAC)**:
   - Configurable policy rules table per resource, required roles, posture, and minimum trust score.
   - Interactive modal to deploy new custom zero-trust rules on the fly.
6. **NIST SP 800-207 Security Reports**:
   - Automated compliance scorecard across all 7 NIST Zero Trust Tenets.
   - PDP evaluation latency metrics (< 2ms).
   - One-click "Export CSV Logs" and "Print Compliance Report".

---

## 👥 Enterprise User Credentials for Testing

| Username | Password | Role | Department | Bound Device ID | MFA |
|---|---|---|---|---|---|
| `alice_admin` | `AdminPass2026!` | `ADMIN` | Security Operations | `DEV-CORP-MAC-01` | RFC 6238 TOTP (printed on dev launch via `run.ps1`) |
| `bob_finance` | `FinancePass2026!` | `FINANCE` | Treasury & Finance | `DEV-CORP-WIN-02` | RFC 6238 TOTP (printed on dev launch via `run.ps1`) |
| `carol_hr` | `HRPass2026!` | `HR` | People & Operations | `DEV-CORP-WIN-03` | Disabled |
| `dave_dev` | `DevPass2026!` | `EMPLOYEE` | Software Engineering | `DEV-CORP-LINUX-04` | Disabled |
| `mallory_attacker`| `RoguePass2026!`| `GUEST` | Rogue Contractor | `DEV-ROGUE-UNMANAGED` | N/A (Untrusted) |

---

## 📜 Compliance & Standards Alignment
- **Architecture**: Enterprise Zero Trust Network Access (ZTNA) & Software-Defined Micro-Segmentation
- **Standard**: NIST Special Publication 800-207 (Zero Trust Architecture)
- **Firewall Engine**: Linux `nftables` (`inet ztna_filter` Default-Deny) + 5 Isolated Docker Bridge Zones
