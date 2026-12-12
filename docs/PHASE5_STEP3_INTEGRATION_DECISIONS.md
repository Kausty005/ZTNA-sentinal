# Phase 5, Step 3 — Frontend Integration Decisions & Coordinated Implementation Plan

**Branch:** `omkar`  
**Status:** **PROPOSED DECISIONS — PENDING MEMBER 1, MEMBER 4, AND TEAM APPROVAL**  
*(None of the proposed backend or Docker changes below have been implemented or approved yet.)*

This document resolves the four integration blockers identified during validation of [MEMBER4_FRONTEND_INTEGRATION_HANDOFF.md](file:///d:/OMKAR/VITP/SEM%205/CDAC/ZTNA-sentinal/docs/MEMBER4_FRONTEND_INTEGRATION_HANDOFF.md) without weakening any Phase 1–4 Zero Trust controls.

---

## Decision Matrix & Approval Status

| ID | Blocker | Proposed Decision | Owner(s) | Approval Status |
|---|---|---|---|---|
| **D1** | Demo TOTP secret bootstrapping (`alice_admin`, `bob_finance`) | Strict dev/demo/test-only opt-in CLI/startup bootstrap via `IdentityProvider.enroll_mfa()`, stdout-only URI output | **Member 1** (backend + tests) | **Pending Member 1 & Team Approval** |
| **D2** | Client Portal attack buttons (`DemoBankApp.triggerAttack`) | Remove/disable attack execution under `FINANCE` Client Portal; centralize simulation in authenticated SOC Admin `SimulatorConsole` | **Member 4** (`dashboard/app.jsx`) | **Pending Member 4 & Team Approval** |
| **D3** | `ContinuousAuthMonitor` MFA scope & `'123456'` fallback | Remove `'123456'`; restrict TOTP verify UI to logged-in caller's own session; make other users' sessions read-only | **Member 4** (`dashboard/app.jsx`) | **Pending Member 4 & Team Approval** |
| **D4** | Docker reverse-proxy topology & trusted peer IP handling | Configurable `BACKEND_HOST`/`BACKEND_PORT` in `server.js` + explicit validated `ZTNA_TRUSTED_PROXY_IPS` allowlist (default empty) + `docker-compose.yml` alignment | **Member 1** (backend) + **Member 4** (`server.js`) + **Infra** (`docker-compose.yml`) | **Pending Member 1 & Team Approval** |

---

## Question 1 — Demo TOTP Provisioning (`alice_admin` & `bob_finance`)

### Context & Current State
- In `backend/app/auth/idp.py` (`lines 157-192`), `alice_admin` and `bob_finance` start with `mfa_enabled: True` and placeholder strings (`"SECURE_ADMIN_MFA_KEY_123"`, `"SECURE_FIN_MFA_KEY_456"`), which `IdentityProvider.verify_mfa()` rejects fail-closed.
- Meanwhile, `POST /api/auth/mfa/enroll` (`backend/app/main.py:827`) requires `get_current_ztna_context` (`allow_step_up=False` — rejecting `STEP_UP_REQUIRED` sessions with `403`). Thus, on an unbootstrapped local server, neither `alice_admin` nor `bob_finance` can log in via HTTP and verify or enroll TOTP.

### Recommended Decision *(Pending Member 1 & Team Approval)*
- Implement an **explicitly opt-in, dev/demo/test-only TOTP provisioning mechanism** controlled by a new resolved config flag `ZTNA_BOOTSTRAP_DEMO_MFA` (default `False` everywhere; fails closed `False` in `production`, `prod`, and unrecognized environments such as `staging`):
  - **Safest location**: A helper `resolve_demo_mfa_bootstrap_enabled()` in `backend/app/config.py`, invoked inside FastAPI `lifespan` / `on_startup` in `backend/app/main.py` (or a standalone CLI script `backend/scripts/bootstrap_demo_mfa.py` called by `run-local.ps1` / `run-local.bat`) **only** when `ZTNA_ENV in {"development", "dev", "demo", "test", "testing"}` **and** `ZTNA_BOOTSTRAP_DEMO_MFA=true`.
  - **Mechanism**: Call existing `IdentityProvider.enroll_mfa("alice_admin")` and `IdentityProvider.enroll_mfa("bob_finance")`, which replaces only invalid placeholders with cryptographically random 160-bit Base32 secrets without silently rotating already-valid secrets.
  - **Secret handling**: Print the resulting `otpauth://` provisioning URI / setup key **only to local developer stdout** during dev/demo startup. **Never** return TOTP secrets, provisioning URIs, or codes in any unauthenticated HTTP endpoint, `AUDIT_LOGS`, or WebSocket broadcast.

### Security Rationale & Rejected Alternatives
- **Rejected — Accepting placeholder secrets or `'123456'`**: Breaks RFC 6238 guarantees and reintroduces hardcoded MFA bypasses.
- **Rejected — Allowing `STEP_UP_REQUIRED` sessions to call `/api/auth/mfa/enroll`**: Enables account takeover if a password is compromised before MFA enrollment.
- **Rejected — Unauthenticated HTTP endpoint returning demo TOTP secrets/QR codes**: Discloses second-factor secrets over HTTP to any network observer.
- **Rejected — Running bootstrap in `production`/`staging`**: Production accounts must undergo authenticated hardware/authenticator enrollment, never auto-bootstrapped stdout printing.

### Files & Ownership
- **Member 1** (requires approval): `backend/app/config.py`, `backend/app/main.py` (or `backend/scripts/bootstrap_demo_mfa.py`), `backend/tests/test_mfa_totp.py`, `backend/tests/test_auth_lifecycle_api.py`.
- **Team / Runner scripts**: `run-local.ps1`, `run-local.bat` (dev demo convenience only, never prod).

### Test Cases & Acceptance Criteria
- `resolve_demo_mfa_bootstrap_enabled()` returns `False` by default, returns `False` (fail-closed) when `ZTNA_ENV` is `production`, `prod`, or `staging` even if `ZTNA_BOOTSTRAP_DEMO_MFA=true`, and rejects non-boolean values with `ValueError`.
- When enabled in `development`/`test`, `alice_admin` and `bob_finance` receive valid 160-bit Base32 secrets (`_decode_totp_secret` valid), never exposing `mfa_secret` or `provisioning_uri` in HTTP responses or `AUDIT_LOGS`.
- When `ZTNA_BOOTSTRAP_DEMO_MFA=false` (default), placeholder secrets continue to fail closed (`verify_mfa` returns `False`).

---

## Question 2 — Client Portal Attack Simulation (`DemoBankApp.triggerAttack`)

### Context & Current State
- `DemoBankApp.triggerAttack` (`dashboard/app.jsx:1800-1810`) calls `useZtna().runScenario(type, username)` -> `POST /api/simulator/run/{scenario_id}`.
- `POST /api/simulator/run/{scenario_id}` enforces `POL-SIM-001` (`ADMIN` role, MFA verified, compliant posture, `min_trust >= 90`) and `ZTNA_ENABLE_SIMULATOR=true`. Under a `FINANCE` session (`bob_finance`) or unauthenticated Client Portal, this call is rejected (`401`/`403`).

### Recommended Decision *(Pending Member 4 & Team Approval)*
- **Remove or disable `DemoBankApp.triggerAttack` scenario execution inside Client Portal** and move all attack simulation triggers exclusively into the authenticated SOC Admin portal (`SimulatorConsole`), where the operator holds an MFA-verified `ADMIN` session (`trust >= 90`).
- Optionally, Client Portal can display an informational note directing demonstrators to trigger attack simulations from the SOC Admin tab (`SimulatorConsole`), **or** hide/disable the attack controls unless an authenticated SOC Admin token is explicitly active in the SOC context (preferred: **remove `triggerAttack` from Client Portal entirely** to preserve strict role separation between end-user Banking Client and SOC Admin).

### Security Rationale & Rejected Alternatives
- **Rationale**: In Zero Trust architecture, a compromised or malicious Client Portal user (`FINANCE`) must never possess authority to trigger controller-wide simulator mutations, IP/device quarantines, or session state injections.
- **Rejected — Granting `FINANCE` access in `POL-SIM-001`**: Violates least privilege and breaks `POL-SIM-001` admin isolation.
- **Rejected — Embedding or sharing an `ADMIN` Bearer token into unauthenticated Client Portal requests**: Leaks privileged admin credentials across user contexts.

### Files & Ownership
- **Member 4**: `dashboard/app.jsx` (`DemoBankApp` around `lines 1800-1960` and UI attack buttons; `SimulatorConsole` handles simulation triggers under `ADMIN` auth).
- Zero backend changes required.

### Test Cases & Acceptance Criteria
- Client Portal (`bob_finance`) contains no failing `POST /api/simulator/run/*` requests and never receives `ADMIN` credentials.
- SOC Admin (`alice_admin` with MFA, trust `>= 90`, `ZTNA_ENABLE_SIMULATOR=true`) can still run all 6 scenarios from `SimulatorConsole` (`200`), and observing Client Portal (`DemoBankApp`) reflects session termination (`401`/`403` from `/api/protected/finance/accounts` polling) when an Admin triggers `posture_degrade` or `impossible_travel` against `bob_finance`.

---

## Question 3 — `ContinuousAuthMonitor` MFA Verification Scope

### Context & Current State
- `ContinuousAuthMonitor` (`dashboard/app.jsx:976-1205`) selects any session in `activeSessions` and calls `POST /api/auth/mfa/verify` (`line 987`) sending `{username: currentSelected.username, mfa_code: mfaCode || '123456', session_id: currentSelected.session_id}` without `Authorization: Bearer`.
- Backend (`backend/app/main.py:757-769`) requires `get_current_auth_lifecycle_context` and **rejects with `403`** whenever `req.username != context["username"]` or `req.session_id != context["session"]["session_id"]`.

### Recommended Decision *(Pending Member 4 & Team Approval)*
- Restrict the Step-Up MFA verification widget in `ContinuousAuthMonitor` **strictly to the currently authenticated operator's own `session_id`** (when `currentSelected.session_id === auth.sessionId` / `currentSelected.username === auth.username`):
  - Send `Authorization: Bearer <auth.token>` and `X-Device-Id: <auth.deviceId>`, omit `'123456'` fallback/placeholder, require an explicit 6-digit numeric TOTP code, and replace stored `auth.token` with the newly rotated `access_token` returned by `/api/auth/mfa/verify`.
- Display **all other users' sessions strictly as read-only monitoring data** (identity, device ID, trust score, MFA state, posture status, source zone), hiding or disabling the Step-Up MFA input when inspecting another user's session with a clear note (*"Step-up MFA verification must be performed by the session owner"*).

### Security Rationale & Rejected Alternatives
- **Rationale**: MFA verification proves live possession of the user's own hardware/TOTP authenticator and binds `mfa_verified=True` + `last_mfa_at` + trust boost to that user's `active_jti`.
- **Rejected — Allowing an Admin to verify MFA on behalf of another user (`username`/`session_id` override)**: Allows an admin token to forge a second user's MFA proof and bypass step-up non-repudiation.
- **Rejected — Retaining `'123456'` default**: Fails RFC 6238 verification (`401`) and obscures broken auth testing.

### Files & Ownership
- **Member 4**: `dashboard/app.jsx` (`ContinuousAuthMonitor` `lines 976-1205` and `ZtnaProvider` `updateAuthToken` callback).
- Zero backend changes required.

### Test Cases & Acceptance Criteria
- Selecting another user's session (`bob_finance`) renders posture/trust telemetry read-only and does not submit cross-user `/api/auth/mfa/verify` calls.
- Selecting the authenticated Admin's own session (`alice_admin`) allows submitting a valid 6-digit TOTP (`200`), updates `auth.token` to the rotated JWT, and updates `elevated_trust_score` without invalidating the SOC dashboard session (`401`).
- Submitting an empty string never sends `'123456'`.

---

## Question 4 — Docker Reverse-Proxy Topology & Trusted-Proxy IP Handling

### Context & Current State
- `docker-compose.yml` (`lines 24-37`) places `ztna-dashboard` (`10.0.1.30`) solely on `dmz_net` (`10.0.1.0/24`), while `ztna-controller` connects to `dmz_net` (`10.0.1.10`), `corp_net` (`10.0.2.10`), `finance_net` (`10.0.4.10`), and `admin_net` (`10.0.5.10`).
- `dashboard/server.js` (`lines 12-14`, `95-96`) hardcodes `BACKEND_HOST = '127.0.0.1'` and `BACKEND_PORT = 8090`, which cannot reach the separate `ztna-controller` container in Docker Compose.
- `backend/app/main.py` (`lines 352-388`) only accepts `claimed_ip` (`LoginRequest.source_ip`) when `request.client.host in ("testclient", "127.0.0.1", "::1")`. Over Docker `dmz_net`, peer IP `10.0.1.30` overrides `claimed_ip` and maps to **`DMZ_PUBLIC`**, blocking all `ADMIN_CORE` / `USER_CORPORATE` endpoints (`403`).

### Recommended Decision *(Pending Member 1 & Team Approval)*
Implement a **two-part coordinated proxy + network boundary fix**:
1. **Configurable Proxy Upstream & Rejected-Upgrade Cleanup (`dashboard/server.js`, Member 4)**:
   - Parameterize `BACKEND_HOST = process.env.BACKEND_HOST || '127.0.0.1'` and `BACKEND_PORT = Number(process.env.BACKEND_PORT || 8090)` (Docker Compose passes `BACKEND_HOST=ztna-controller` and `BACKEND_PORT=8000`).
   - Add `proxyReq.on('response', ...)` on WebSocket upgrades so pre-accept rejections (`403`) close cleanly instead of hanging.
2. **Explicit Validated Trusted-Proxy Allowlist (`backend/app/config.py` & `backend/app/main.py`, Member 1 approval required)**:
   - Add `ZTNA_TRUSTED_PROXY_IPS` env config (parsed & strictly validated as IPv4/IPv6 addresses or CIDRs via `ipaddress.ip_network(..., strict=False)` in `config.py`; **defaults to empty `[]`**, rejecting invalid CIDRs and refusing `"0.0.0.0/0"` / `"::/0"` / wildcard `"*"`!).
   - In `_resolve_trusted_client_ip(request, claimed_ip)`:
     - Loopback (`127.0.0.1`, `::1`, `testclient`) preserves existing local proxy / `TestClient` behavior.
     - Only when the **actual socket peer IP** (`request.client.host`) matches an entry in `ZTNA_TRUSTED_PROXY_IPS`:
       - Parse `X-Forwarded-For` right-to-left (dropping trusted proxy hops) to extract the first untrusted client IP validated via `ipaddress.ip_address` (or in `development`/`demo`/`test` only, fall back to validated `claimed_ip` if no `X-Forwarded-For` chain was added by an edge proxy).
     - When `request.client.host` is **NOT** in `ZTNA_TRUSTED_PROXY_IPS` (or `ZTNA_TRUSTED_PROXY_IPS` is empty): **completely ignore `X-Forwarded-For`, `X-Real-IP`, and `claimed_ip`**, returning `peer_host` directly!
     - Never trust `X-Source-Zone` or `LoginRequest.source_zone` regardless of proxy trust; always derive zone server-side via `_derive_source_zone_from_ip`.
3. **Docker Compose Network Alignment (`docker-compose.yml`, Infra / Team approval required)**:
   - Move `ztna-dashboard` onto `corp_net` (or a dedicated internal proxy network) rather than `dmz_net`, configure `BACKEND_HOST=ztna-controller` and `BACKEND_PORT=8000`, set `ZTNA_TRUSTED_PROXY_IPS=<dashboard_proxy_ip>` explicitly (not a broad subnet), set `ZTNA_CORS_ORIGINS=http://localhost:3050` in dev, and require a strong `ZTNA_JWT_SECRET` in production.

### Security Rationale & Rejected Alternatives
- **Rejected — Blindly reading `X-Forwarded-For` or `X-Real-IP` for any request**: Trivial header spoofing allows any external attacker (`DMZ_PUBLIC`) to claim `10.0.5.99` (`ADMIN_CORE`).
- **Rejected — Adding `0.0.0.0/0` or `10.0.0.0/8` as trusted proxies**: Lets any compromised DMZ container spoof internal corporate/admin IPs.
- **Rejected — Allowing `DMZ_PUBLIC` in `POL-ADM-*`, `POL-NET-*`, `POL-SIEM-*`, `POL-SIM-*`**: Breaks Zone-Tier Micro-Segmentation across the entire ZTNA model.

### Files & Ownership
- **Member 1** (requires approval): `backend/app/config.py` (`resolve_trusted_proxy_networks`), `backend/app/main.py` (`_resolve_trusted_client_ip`), `backend/tests/` (proxy spoofing & `ZTNA_TRUSTED_PROXY_IPS` tests).
- **Member 4**: `dashboard/server.js` (`BACKEND_HOST`/`BACKEND_PORT` env support + rejected WS `'response'` handler).
- **Team / Infra**: `docker-compose.yml` (`ztna-dashboard` network, env vars, production secret hygiene).

### Test Cases & Acceptance Criteria
- Unconfigured `ZTNA_TRUSTED_PROXY_IPS` (`[]`) ignores `X-Forwarded-For: 10.0.5.50` from peer `10.0.1.30` and still resolves `10.0.1.30` (`DMZ_PUBLIC` -> `403`).
- `resolve_trusted_proxy_networks("0.0.0.0/0")` or `"::/0"` or `"*"` raises `ValueError`.
- Configured `ZTNA_TRUSTED_PROXY_IPS="10.0.2.30"` accepts valid `X-Forwarded-For` from peer `10.0.2.30` only, rejects non-proxy peer `10.0.1.99`, and continues rejecting spoofed `X-Source-Zone` (`403 SOURCE_ZONE_MISMATCH`).
- Docker `ztna-dashboard` (`server.js`) proxies both REST `/api/*` and WS `/ws/telemetry` (including `101` and `403` rejection) cleanly to `ztna-controller:8000`.

---

## Cross-Member Dependencies & Staged Implementation Order

Execute strictly in order so neither Member 1 nor Member 4 overwrites shared assumptions or breaks tests:

1. **Stage A — Team Sign-Off & Member 1 Backend Foundation** *(Owner: Member 1, after approval)*
   - Approve Decisions D1 & D4.
   - Implement `ZTNA_BOOTSTRAP_DEMO_MFA` (dev/demo/test-only) and `ZTNA_TRUSTED_PROXY_IPS` in `backend/app/config.py`, `backend/app/main.py` + unit/API tests; verify `pytest -v backend/tests/` remains `100%` passing.
2. **Stage B — Proxy & Docker Infrastructure Alignment** *(Owners: Member 4 + Infra)*
   - Update `dashboard/server.js` (`BACKEND_HOST`/`BACKEND_PORT` env vars + `proxyReq.on('response')` WS close handling).
   - Update `docker-compose.yml` / `run-local.ps1` / `run-local.bat` with approved network & dev env vars (`ZTNA_ENV=development`, `ZTNA_ENABLE_SIMULATOR=true`, `ZTNA_BOOTSTRAP_DEMO_MFA=true`, `ZTNA_TRUSTED_PROXY_IPS`).
3. **Stage C — Frontend Core Auth, Token Lifecycle & WebSocket Ticket Integration** *(Owner: Member 4)*
   - Update `dashboard/app.jsx` (`App`, `ZtnaProvider` `authFetch` + Admin login/TOTP gate + `POST /api/auth/ws-ticket` + `new WebSocket(wsUrl, ["ztna-ticket", ticket])`).
4. **Stage D — Frontend Sub-Views, Client Portal & Cleanup** *(Owner: Member 4)*
   - Update `PolicyRulesEditor` (strict PDP payload + errors), `SecurityReports` (`fetch` + `Blob` CSV download), `TopologyMap` & `SimulatorConsole` (Bearer auth + `403` simulator-disabled notice), `ContinuousAuthMonitor` (Decision D3), `DemoBankApp` (Decision D2 + Finance MFA step-up + remove pre-login `clear-quarantine`), and retire stale `dashboard/src/` JS/JSX after migrating `/src/index.css`.
5. **Stage E — End-to-End Integration Verification** *(Owners: Member 1 + Member 4)*
   - Run `pytest -v backend/tests/`.
   - Update and execute `test-scenarios.py` with authenticated Admin + TOTP login + `ZTNA_ENABLE_SIMULATOR=true`.
   - Smoke-test full browser UI flow across local (`:3050`) and Docker Compose topologies.
