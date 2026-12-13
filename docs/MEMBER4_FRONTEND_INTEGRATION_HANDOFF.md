# Member 4 Frontend Integration Handoff — ZTNA Sentinel

**Target Branch:** `omkar`  
**Audience:** Member 4 (Dashboard & Client Portal Frontend) and Deployment Integration  
**Backend Baseline Verified:** `122 passed` (`pytest -v backend/tests/`)  
**Active Frontend Entry:** `dashboard/index.html` + `dashboard/app.jsx` served via `dashboard/server.js` (`:3050` -> `127.0.0.1:8090`)

> [!IMPORTANT]
> The backend now enforces Zero Trust Continuous Authentication, RFC 6238 TOTP MFA, strict PDP/PEP authorization, server-derived network zones, explicit CORS allowlists, single-use WebSocket ticket authentication, and fail-closed simulator controls. Every protected API call from `dashboard/app.jsx` must be updated to conform to these contracts—backend security policies will **not** be relaxed to accommodate unauthenticated UI flows.

---

## Summary of Required Changes

| # | Area | Primary Target(s) | Key Action Required |
|---|---|---|---|
| 1 | Admin Login & TOTP MFA | `dashboard/app.jsx` (`ZtnaProvider`, `App`) | Add Admin login + `/api/auth/mfa/verify` gate; address placeholder TOTP bootstrap |
| 2 | Bearer Token & Device ID | `dashboard/app.jsx` (`ZtnaProvider`, `DemoBankApp`) | Store `access_token` + `device_id`, send `Authorization` + `X-Device-Id`, track rotated JWT after MFA |
| 3 | Protected Dashboard Endpoints | `dashboard/app.jsx` (`ZtnaProvider`, `SecurityReports`, `PolicyRulesEditor`, `TopologyMap`) | Require authenticated Admin MFA session before fetching; inject `Authorization` headers |
| 4 | Policy Management | `dashboard/app.jsx` (`PolicyRulesEditor`) | Send full PDP schema (`allowed_actions`, `allowed_source_zones`, `effect`, etc.); handle `403`/`409`/`400` |
| 5 | SIEM, Network & Simulator | `dashboard/app.jsx` (`ZtnaProvider`, `SocOverview`, `TopologyMap`, `SimulatorConsole`) | Add Admin Bearer tokens; handle `403` when simulator disabled |
| 6 | WebSocket Ticket Auth | `dashboard/app.jsx` (`ZtnaProvider`) | Call `POST /api/auth/ws-ticket` and connect with `new WebSocket(wsUrl, ["ztna-ticket", ticket])` |
| 7 | Rejected Upgrade Handling | `dashboard/server.js` (`server.on('upgrade')`) | Handle `proxyReq.on('response')` to close rejected sockets cleanly |
| 8 | Authenticated CSV Download | `dashboard/app.jsx` (`SecurityReports`) | Replace `window.open(...)` with `fetch()` + `Blob` object URL download |
| 9 | Finance Step-Up & Polling | `dashboard/app.jsx` (`DemoBankApp`) | Pause protected polling on `STEP_UP_REQUIRED`, verify TOTP first, update stored JWT |
| 10 | Remove Insecure Demo Shortcuts | `dashboard/app.jsx` (`ContinuousAuthMonitor`, `DemoBankApp`) | Remove `'123456'` MFA default and pre-login `POST /api/siem/clear-quarantine` |
| 11 | Simulator Dev Config | `run-local.ps1`, `run-local.bat`, `docker-compose.yml` | Set `ZTNA_ENV=development` and `ZTNA_ENABLE_SIMULATOR=true` for demo runs |
| 12 | Docker Proxy & CORS/JWT | `docker-compose.yml`, deployment config | Resolve `10.0.1.30` (`DMZ_PUBLIC`) proxy IP trap; set `ZTNA_CORS_ORIGINS` & `ZTNA_JWT_SECRET` |
| 13 | Retire `dashboard/src/` | `dashboard/src/`, `dashboard/index.html`, `dashboard/vite.config.js` | Retire unused `dashboard/src/*.jsx` targeting `:8000`; retain/relocate `index.css` |

---

## 1. Admin Login and TOTP MFA Enrollment / Verification

### Current Frontend Behavior
- `App` (`dashboard/app.jsx:1965-2025`) switches directly from the landing screen (`viewMode === 'landing'`) into `<ZtnaProvider>` -> `<SocOverview />` (`viewMode === 'soc'`) without requiring any login or MFA step.

### Required Backend Contract
- `POST /api/auth/login` (`backend/app/main.py:632`):
  - Body: `{"username": str, "password": str, "source_ip": str, "country": str, "device_telemetry"?: {...}}` (`source_zone` in body is ignored by server).
  - Success (`200`): returns `{"status": "success", "mfa_required": bool, "session_status": "STEP_UP_REQUIRED" | "ACTIVE", "auth": {...}, "token": {"access_token": str, "token_type": "bearer", "expires_in": int, "session_id": str, "initial_trust_score": float}, "posture": {...}, "trust": {...}}`.
  - Failure: `401` (`"Invalid username or password"`), `403` (client IP under quarantine).
- `POST /api/auth/mfa/verify` (`backend/app/main.py:757`):
  - Requires `Authorization: Bearer <step_up_or_active_token>` (`STEP_UP_REQUIRED` allowed).
  - Body: `{"mfa_code": "<6-digit TOTP>", "username"?: str, "session_id"?: str}` (username/session_id must match the Bearer session if sent).
  - Success (`200`): activates session, applies one-time `+15.0` trust boost, rotates `jti`, and returns a **new** `access_token` (`{"access_token": str, "session_id": str, "session_status": "ACTIVE", "elevated_trust_score": float, "trust_score": float, ...}`).
- `POST /api/auth/mfa/enroll` and `POST /api/auth/mfa/enroll/confirm` (`backend/app/main.py:827-895`):
  - Protected by `get_current_ztna_context` (`allow_step_up=False` — `STEP_UP_REQUIRED` sessions are **rejected with `403`**). Returns `secret`, `provisioning_uri`, and `expires_in` (`300s`) with `Cache-Control: no-store`.
- **Important TOTP Bootstrap Note (`backend/app/auth/idp.py:157-192`)**:
  - `alice_admin` (`AdminPass2026!`) and `bob_finance` (`FinancePass2026!`) start with `mfa_enabled: True` and placeholder strings (`"SECURE_ADMIN_MFA_KEY_123"`, `"SECURE_FIN_MFA_KEY_456"`), which RFC 6238 verification rejects fail-closed until `IdentityProvider.enroll_mfa(...)` replaces them with valid 160-bit Base32 secrets. Fresh prototype deployments should provision real TOTP secrets via backend bootstrap/CLI (or `carol_hr`/`dave_dev` non-MFA users can self-enroll via `/api/auth/mfa/enroll` while `ACTIVE`).

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `App`, `ZtnaProvider`, and add an `AdminAuthGate` / login + TOTP step-up view inside the SOC shell.

### Expected Success & Failure Behavior
- **Success**: Admin logs in (`200`), completes TOTP verification (`200`), replaces the pre-MFA JWT with the new `access_token` from `/api/auth/mfa/verify`, and then loads SOC telemetry and WebSocket feed.
- **Failure**: Unverified `STEP_UP_REQUIRED` tokens hitting admin endpoints receive `403` (`"Step-Up MFA verification required before accessing protected resources"`). Bad passwords or expired/replayed TOTP codes return `401`.

### Verification Test
1. Open SOC Admin view -> confirm no `/api/auth/sessions`, `/api/policies`, or `/ws/telemetry` requests fire while unauthenticated.
2. Log in with `alice_admin` -> confirm `session_status === "STEP_UP_REQUIRED"` triggers the TOTP prompt.
3. Submit a wrong 6-digit code -> confirm `401` UI error without granting dashboard access.
4. Submit a valid current RFC 6238 TOTP -> confirm `200`, `session_status === "ACTIVE"`, and SOC dashboard populates.

---

## 2. Bearer Token and Device ID Handling

### Current Frontend Behavior
- `ZtnaProvider` (`dashboard/app.jsx:125-263`) stores no auth token or device ID and sends unauthenticated `fetch(...)` calls.
- `DemoBankApp` (`dashboard/app.jsx:1731-1788`) stores `token`, omits `X-Device-Id`, and never refreshes `token` on `mfa/verify`.

### Required Backend Contract
- `_authenticate_ztna_session` (`backend/app/main.py:299-364`):
  - Requires `Authorization: Bearer <access_token>`.
  - Enforces `claims.jti == session.active_jti`, `claims.sub == session.username`, `claims.device_id == session.device_id`, and session status in `("ACTIVE", ...)` (`STEP_UP_REQUIRED` allowed only on `/api/auth/mfa/verify` and `/api/auth/logout`).
  - If header `X-Device-Id` is sent, it **must** match the session's bound `device_id` (`403 "Device identifier mismatch for authenticated session"` on mismatch).
- `POST /api/auth/mfa/verify` rotates `active_jti`, **immediately invalidating the old pre-MFA JWT** (`401 "ZTNA token has been superseded or revoked"` if reused).
- `POST /api/auth/logout` revokes only the current session and clears `active_jti`.

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `ZtnaProvider` (centralized `authFetch` helper storing `{ token, deviceId, sessionId, username, role, sessionStatus }` in React state/sessionStorage), `DemoBankApp` (`handleLogin`, `handleVerifyMfa`, `handleLogout`).

### Expected Success & Failure Behavior
- **Success**: Every authenticated `fetch` sends `Authorization: Bearer <token>` and `X-Device-Id: <assigned_device_id>`. After MFA verification, all subsequent requests use the newly returned `access_token`.
- **Failure**: Any `401` (expired, revoked, superseded `jti`) clears auth state and returns user cleanly to the login prompt instead of continuing to poll in the background.

### Verification Test
1. Verify all outgoing `/api/*` requests in browser DevTools include `Authorization: Bearer ...` and `X-Device-Id`.
2. Call `POST /api/auth/logout` (or trigger `401` via expired token) -> confirm polling stops and UI resets to login.

---

## 3. Authenticated Requests to Every Protected Dashboard Endpoint

### Current Frontend Behavior
- `ZtnaProvider.fetchAllInitialData` (`dashboard/app.jsx:147-172`) polls 7 endpoints every 8 seconds without any `Authorization` header:
  - `/api/telemetry/stats`
  - `/api/audit/logs?limit=30`
  - `/api/auth/sessions`
  - `/api/siem/alerts?limit=20`
  - `/api/network/flows?limit=30`
  - `/api/policies`
  - `/api/siem/quarantined`
- `SecurityReports` (`dashboard/app.jsx:1595`) fetches `/api/reports/nist` without headers.

### Required Backend Contract
All of these now enforce `get_admin_ztna_context` + `_enforce_protected_access`:

| Endpoint | Method | Policy ID | `min_trust` | Required Role / MFA / Device / Zone |
|---|---|---|---|---|
| `/api/telemetry/stats` | `GET` | `POL-TEL-001` | `80` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/siem/alerts` | `GET` | `POL-SIEM-001` | `80` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/siem/quarantined` | `GET` | `POL-SIEM-002` | `80` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/network/zones` | `GET` | `POL-NET-001` | `80` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/network/flows` | `GET` | `POL-NET-002` | `80` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/audit/logs` | `GET` | `POL-AUD-001` | `85` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/reports/nist` | `GET` | `POL-REP-001` | `85` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/auth/sessions` | `GET` | `POL-ADM-003` | `90` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/policies` | `GET` | `POL-ADM-001` | `90` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/auth/users` | `GET` | `POL-ADM-004` | `90` | `ADMIN`, MFA, compliant, `USER_CORPORATE`/`ADMIN_CORE` |
| `/api/auth/me` | `GET` | `POL-USR-001` | `50` | Authenticated user, compliant, non-DMZ |

*(Note: `GET /api/audit/logs` masks `session_id` and redacts failed-login internal reasons to `"Authentication failed"`; `GET /api/auth/sessions` uses sanitized session records without `active_jti`.)*

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `ZtnaProvider` (`fetchAllInitialData`, `useEffect` polling guard), `SecurityReports` (`useEffect` fetch of `/api/reports/nist`).

### Expected Success & Failure Behavior
- **Success**: Authenticated `ADMIN` with MFA, compliant posture, and trust `>= 90` receives `200` on all SOC dashboard endpoints.
- **Failure**: Missing token -> `401`; non-admin, unverified MFA, trust below `min_trust`, or `DMZ_PUBLIC` -> `403`.

### Verification Test
1. Log in as `alice_admin` + MFA -> verify all 7 endpoints in `fetchAllInitialData` and `/api/reports/nist` return `200`.
2. Log in with `bob_finance` (`FINANCE`) token -> verify admin SOC views receive `403` and display an authorization error banner.

---

## 4. Authenticated Policy Management

### Current Frontend Behavior
- `PolicyRulesEditor` (`dashboard/app.jsx:1378-1408`) posts `newPolicy` to `POST /api/policies` with no `Authorization` header and omits `effect`, `allowed_actions`, and `allowed_source_zones`. It also provides no feedback on `400`/`403`/`409` failures.

### Required Backend Contract
- `GET /api/policies` (`POL-ADM-001`, `min_trust: 90`)
- `POST /api/policies` (`POL-ADM-001`, `min_trust: 90`) — strict schema (`backend/app/policy/pdp.py:326-481`):
  - Allowed keys only: `id` (`^POL-[A-Za-z0-9_-]{2,32}$`), `resource` (must start with `/api/` or equal `/ws/telemetry`, no `..`, `?`, `#`, whitespace, or `/api/*`), `zone` (valid `NETWORK_ZONES` key), `effect` (`"ALLOW"` | `"DENY"`), `allowed_actions` (non-empty subset of `GET, POST, PUT, PATCH, DELETE`), `allowed_source_zones` (non-empty list of valid `NETWORK_ZONES`), `min_trust` (`0..100`), `required_roles` (non-empty valid roles; `"*"` disallowed on internal `ALLOW`), `require_mfa` (`bool`), `require_compliant_device` (`bool`), `sensitivity` (`PUBLIC|INTERNAL|RESTRICTED|CONFIDENTIAL|CRITICAL|TOP_SECRET`), optional `description`, `allow_prefix`, `protected`.
  - Unknown fields -> `400`; duplicate ID -> `409`; colliding rule on mandatory resource -> `403`.
- `PUT /api/policies/{policy_id}` & `DELETE /api/policies/{policy_id}` (`POL-ADM-002`, `min_trust: 90`):
  - Mandatory `SYSTEM_PROTECTED_POLICY_IDS` (`24` built-in rules) cannot be deleted (`403`) or weakened (`403`).

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `PolicyRulesEditor` (`newPolicy` initial state, form inputs for `allowed_actions`, `allowed_source_zones`, `effect`, `Authorization` header, error surfacing on non-`res.ok`).

### Expected Success & Failure Behavior
- **Success**: Creating a custom policy such as `POL-901` (`/api/protected/research/vault`) with `allowed_actions: ["GET"]`, `allowed_source_zones: ["USER_CORPORATE", "ADMIN_CORE"]`, `effect: "ALLOW"` returns `200`.
- **Failure**: Omitting `allowed_actions` returns `400`; duplicate ID returns `409`; attempting to edit/delete built-in `POL-*` returns `403`.

### Verification Test
1. Create a valid custom policy via UI -> verify `200` and live table update.
2. Submit an invalid policy (e.g., empty actions or duplicate ID `POL-005`) -> verify UI surfaces the `400`/`409` `detail` message cleanly.

---

## 5. Authenticated SIEM, Network, and Simulator Operations

### Current Frontend Behavior
- `ZtnaProvider.runScenario` (`dashboard/app.jsx:236-253`) calls `POST /api/simulator/run/${scenarioId}` unauthenticated.
- `ZtnaProvider.clearQuarantine` (`dashboard/app.jsx:255-262`) calls `POST /api/siem/clear-quarantine?entity=...` unauthenticated.
- `TopologyMap.handleTestFlow` (`dashboard/app.jsx:728-738`) calls `POST /api/network/simulate-flow?...` unauthenticated.

### Required Backend Contract
- `POST /api/siem/clear-quarantine?entity=...` (`POL-SIEM-003`, `ADMIN`, MFA, compliant, `min_trust >= 90`):
  - `entity` must be a valid IPv4/IPv6 address or device identifier (`^[A-Za-z0-9._:-]{2,64}$`; `400` otherwise).
- `POST /api/simulator/run/{scenario_id}` (`POL-SIM-001`, `min_trust >= 90`) and `POST /api/network/simulate-flow` (`POL-SIM-002`, `min_trust >= 90`):
  - Require `_is_simulator_enabled() == True` (**fails closed with `403` when disabled or in production**).
  - `scenario_id` must be one of `legitimate`, `trust_decay`, `lateral_attack`, `posture_degrade`, `brute_force`, `impossible_travel` (`404` otherwise).
  - `/api/network/simulate-flow` validates `source_zone`/`dest_zone` in `NETWORK_ZONES` (`400`) and `trust_score` in `0..100` (`422`).
- Never send spoofed `X-Source-Zone` headers; mismatch against server-derived zone yields `403 SOURCE_ZONE_MISMATCH`.

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `ZtnaProvider` (`runScenario`, `clearQuarantine`), `TopologyMap` (`handleTestFlow`), `SimulatorConsole` (handle `403` simulator-disabled state gracefully).

### Expected Success & Failure Behavior
- **Success**: Authorized `ADMIN` (`trust >= 90`, `ZTNA_ENABLE_SIMULATOR=true`) executes scenarios, simulated flows, and quarantine lifts (`200`).
- **Failure**: Simulator disabled (`403` `"Security simulator is disabled in the current environment"`), insufficient trust/role (`403`), or bad zone/entity (`400`) fails safely without mutating state.

### Verification Test
1. Trigger a brute-force quarantine, then click `Dismiss / Lift` (`SocOverview:688`) as authenticated `alice_admin` -> confirm `200` and quarantine cleared.
2. Run a simulator scenario with `ZTNA_ENABLE_SIMULATOR` unset vs `ZTNA_ENABLE_SIMULATOR=true` -> confirm clean `403` notice when disabled and `200` execution when enabled.

---

## 6. Secure WebSocket Ticket Acquisition and Subprotocol Handshake

### Current Frontend Behavior
- `ZtnaProvider` (`dashboard/app.jsx:177-231`) connects anonymously via `new WebSocket(wsUrl)` without any authentication or ticket handshake, and retries blindly every 3s on `onclose`.

### Required Backend Contract
1. Acquire a short-lived (`30s`), single-use ticket over HTTPS using the active `ADMIN` + MFA Bearer token (`POL-WS-TICKET-001`, `min_trust >= 85`):
   - `POST /api/auth/ws-ticket` with `Authorization: Bearer <token>` (and `X-Device-Id` if used).
   - Response (`200`, `Cache-Control: no-store`): `{"ticket": "wst_...", "expires_in": 30, "expires_at": <float>, "token_type": "ws-ticket"}`.
2. Open the WebSocket passing the subprotocol pair (never pass JWT or ticket in `?token=` / `?ticket=` query parameters!):
   ```js
   const ws = new WebSocket(wsUrl, ["ztna-ticket", ticket]);
   ```
3. Backend validation (`/ws/telemetry`, `POL-WS-001`, `min_trust >= 85`):
   - Rejects query-string tokens/tickets and malformed subprotocols with close code `1008` before `accept()`.
   - Consumes the ticket atomically once (`consume_ws_ticket`), verifies active session + `active_jti` + MFA + device + `POL-WS-001`.
   - Accepts using **only** `subprotocol="ztna-ticket"` (never echoes the raw ticket).
   - Sends sanitized `INITIAL_SNAPSHOT` (`active_sessions` from `get_sanitized_telemetry_sessions(include_inactive=False)`, redacted `recent_logs`, sanitized `recent_alerts`).
   - Disconnects socket (`1008`) automatically if session logs out, expires, revokes, or is quarantined.

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `ZtnaProvider` (`connectWs` async flow: request fresh ticket from `POST /api/auth/ws-ticket` immediately before `new WebSocket(wsUrl, ["ztna-ticket", ticket])`; only connect when authenticated as MFA-verified `ADMIN`; mint a brand-new ticket on every reconnect; back off on `1008` / `401` / `403` rather than spinning infinitely).

### Expected Success & Failure Behavior
- **Success**: Browser `ws.protocol === "ztna-ticket"`, receives `INITIAL_SNAPSHOT` (`active_sessions` has no `active_jti`/secrets), and live events stream normally.
- **Failure**: Expired (>30s), reused, or missing ticket closes with code `1008` without leaking snapshot data.

### Verification Test
1. Inspect WS handshake in Browser DevTools Network tab: confirm `Sec-WebSocket-Protocol: ztna-ticket, wst_...` on request, `Sec-WebSocket-Protocol: ztna-ticket` on `101` response, no token in URL query string, and `INITIAL_SNAPSHOT` populates UI.
2. Refresh or reconnect -> confirm a fresh `/api/auth/ws-ticket` call runs and no ticket is ever reused.

---

## 7. WebSocket Rejected-Upgrade Handling in `dashboard/server.js`

### Current Frontend Behavior
- `dashboard/server.js:87-132` attaches `proxyReq.on('upgrade', ...)` and `proxyReq.on('error', ...)` when proxying `/ws`, **but has no `proxyReq.on('response', ...)` handler**.
- When FastAPI closes an unaccepted WebSocket handshake (`await websocket.close(code=1008)` -> HTTP `403 Forbidden`), Node emits a `'response'` event on `proxyReq` instead of `'upgrade'`, causing the client upgrade socket to hang without closing promptly.

### Required Backend / Proxy Behavior
- Attach `proxyReq.on('response', (proxyRes) => { ... })` to forward the rejection status (or cleanly destroy/close `socket`) and destroy `proxyRes`, ensuring immediate rejection propagation to the browser.

### Exact Frontend Files / Functions to Change
- `dashboard/server.js`: `server.on('upgrade', ...)` (`lines 94-128`).

### Expected Success & Failure Behavior
- **Success**: Authorized `/ws/telemetry` upgrades receive `101 Switching Protocols` and pipe frames normally.
- **Failure**: Rejected `/ws/telemetry` handshakes close immediately in the browser (`onerror`/`onclose`) rather than hanging open.

### Verification Test
1. Open `/ws/telemetry` through `localhost:3050` with an invalid ticket (`["ztna-ticket", "wst_invalid"]`) -> confirm immediate WebSocket failure/close with zero hang.

---

## 8. Authenticated CSV Report Download Using `fetch` and `Blob`

### Current Frontend Behavior
- `SecurityReports.handleDownloadCsv` (`dashboard/app.jsx:1607-1609`) runs `window.open('/api/reports/logs/csv', '_blank')`. Browser navigation via `window.open` cannot attach `Authorization: Bearer <token>`, so it will always fail with `401`.

### Required Backend Contract
- `GET /api/reports/logs/csv` (`POL-REP-002`, `ADMIN`, MFA, compliant, `min_trust >= 90`):
  - Returns `text/csv` with `Content-Disposition: attachment; filename=ztna_audit_logs.csv`, `Cache-Control: no-store`, redacted audit logs, and spreadsheet formula neutralization (`'=` / `'+` / `'-` / `'@`).

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `SecurityReports` (`handleDownloadCsv`).

### Expected Success & Failure Behavior
- **Success**: Async `fetch('/api/reports/logs/csv', { headers: { Authorization: ... } })` verifies `res.ok`, converts `await res.blob()`, creates a temporary `URL.createObjectURL(blob)` anchor download (`ztna_audit_logs.csv`), and revokes the object URL cleanly.
- **Failure**: `401`/`403` displays an error banner instead of opening a blank tab with JSON `{"detail": "..."}`.

### Verification Test
1. Click `Export CSV Logs` as authenticated `alice_admin` (trust >= 90) -> verify `ztna_audit_logs.csv` downloads cleanly with redacted `session_id`/reasons.

---

## 9. Finance Login Step-Up Flow and Protected Workload Polling

### Current Frontend Behavior
- `DemoBankApp` (`dashboard/app.jsx:1729-1825`):
  - `handleLogin` stores `setToken(data.token.access_token)` unconditionally on `200`, even when `data.mfa_required === true` / `data.session_status === "STEP_UP_REQUIRED"`.
  - Immediately triggers `useEffect` polling `GET /api/protected/finance/accounts` every 3s (`line 1744`), which is rejected with `403` (`"Step-Up MFA verification required before accessing protected resources"`), causing `setSessionTerminated(true)` before the user ever enters MFA!

### Required Backend Contract
- `bob_finance` has `mfa_enabled: True`:
  - `POST /api/auth/login` returns `mfa_required: true`, `session_status: "STEP_UP_REQUIRED"`, and a pre-MFA token usable **only** on `/api/auth/mfa/verify` and `/api/auth/logout`.
  - `GET /api/protected/finance/accounts` (`POL-004`, `min_trust >= 80`, `FINANCE`/`ADMIN`, MFA) and `POST /api/protected/finance/transfer` (`POL-005`, `min_trust >= 88`, `FINANCE`/`ADMIN`, MFA) require `ACTIVE` session + `mfa_verified: true`.
  - `POST /api/auth/mfa/verify` returns the **new elevated `access_token`** (`session_status: "ACTIVE"`), which must replace the pre-MFA token in `DemoBankApp` state before polling starts.

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`: `DemoBankApp` (split state into `authStatus` (`unauthenticated` | `step_up_required` | `active`), only start the 3s `/api/protected/finance/accounts` polling `useEffect` when `authStatus === 'active'`, add a TOTP verification form calling `POST /api/auth/mfa/verify` and updating `token` to `data.access_token`).

### Expected Success & Failure Behavior
- **Success**: `bob_finance` logs in -> sees Step-Up TOTP prompt -> verifies TOTP -> receives elevated token & `session_status === "ACTIVE"` -> `/api/protected/finance/accounts` polling returns `200` and `/api/protected/finance/transfer` succeeds.
- **Failure**: If trust later decays `< 88` or session is quarantined/revoked (`impossible_travel`, `posture_degrade`), `403`/`401` transitions cleanly to `SESSION TERMINATED` with backend `detail`.

### Verification Test
1. Log in as `bob_finance` in Client Portal -> verify Step-Up MFA form renders and `/api/protected/finance/accounts` is NOT called yet.
2. Complete valid TOTP -> verify accounts polling returns `200` and wire transfer succeeds; trigger `impossible_travel` and verify wire transfer fails with `403`.

---

## 10. Removal of Hardcoded MFA Codes & Unauthenticated Quarantine Clearing

### Current Frontend Behavior
- `ContinuousAuthMonitor.handleVerifyMfa` (`dashboard/app.jsx:992`): sends `mfa_code: mfaCode || '123456'`, and input placeholder (`line 1171`) reads `"Enter code: 123456"`; also lacks `Authorization: Bearer ...` header (`line 987`).
- `DemoBankApp.handleLogin` (`dashboard/app.jsx:1763`): executes `await fetch('/api/siem/clear-quarantine?entity=...', { method: 'POST' })` unauthenticated before every login attempt.

### Required Backend Contract
- `POST /api/auth/mfa/verify` enforces genuine RFC 6238 6-digit TOTP against the **Bearer caller's own session** (does not permit an admin Bearer token to submit another user's `username`/`session_id` — cross-session/user verification returns `403`!).
- `POST /api/siem/clear-quarantine` (`POL-SIEM-003`) strictly requires authenticated MFA-verified `ADMIN` with `min_trust >= 90` (`401` when unauthenticated; client login flows must **never** auto-clear IP quarantines!).

### Exact Frontend Files / Functions to Change
- `dashboard/app.jsx`:
  - `ContinuousAuthMonitor` (`lines 984-1007`, `1169-1187`): remove `|| '123456'` fallback, update placeholder (`"Enter 6-digit TOTP"`), validate 6-digit input before submit, include caller's `Authorization: Bearer` header, and bind MFA step-up to the **currently authenticated operator session** (note cross-user session override in `ContinuousAuthMonitor` is rejected `403` by `main.py:765-768`).
  - `DemoBankApp.handleLogin` (`line 1763`): delete the unauthenticated `POST /api/siem/clear-quarantine` call completely; display `403` IP quarantine message if the client IP is quarantined so an Admin must lift it from SOC Overview.

### Expected Success & Failure Behavior
- **Success**: Genuine 6-digit TOTP verifies the authenticated user's session; genuine brute-force quarantine blocks further login attempts (`403`) until explicitly cleared by an `ADMIN` in SOC Overview.
- **Failure**: Submitting empty/`123456` TOTP fails client validation or returns `401`.

### Verification Test
1. Trigger 3 failed logins in Client Portal -> verify 4th attempt returns `403` quarantine instead of self-clearing.
2. Verify empty MFA submission in `ContinuousAuthMonitor` does not send `'123456'`.

---

## 11. Simulator Development Configuration

### Current Frontend / Runner Behavior
- `run-local.ps1`, `run-local.bat`, `docker-compose.yml`, and `test-scenarios.py` do not set `ZTNA_ENABLE_SIMULATOR`.
- `SimulatorConsole` (`dashboard/app.jsx:1208+`) and `TopologyMap` assume simulator routes are always enabled.

### Required Backend Contract
- `config.resolve_simulator_enabled()` (`backend/app/config.py:85-129`) defaults to **`False`** everywhere and fails closed (`False`) in `production`/`prod` or unknown environments even if `ZTNA_ENABLE_SIMULATOR=true` is set.
- `POST /api/simulator/run/{scenario_id}` (`POL-SIM-001`) and `POST /api/network/simulate-flow` (`POL-SIM-002`) return `403` (`"Security simulator is disabled in the current environment"`) unless **both**:
  1. `ZTNA_ENV` is one of `development`, `dev`, `demo`, `test`, `testing`, **and**
  2. `ZTNA_ENABLE_SIMULATOR=true` (or `1` / `yes` / `on`), **and**
  3. Caller holds an active MFA-verified `ADMIN` session with compliant device and `trust >= 90`.

### Exact Files Requiring Configuration Updates (Deployment / Runner / UI Handling)
- Dev runners (`run-local.ps1`, `run-local.bat`, `docker-compose.yml` dev profile): set `ZTNA_ENV=development` and `ZTNA_ENABLE_SIMULATOR=true` for interactive demos.
- `test-scenarios.py`: authenticate via `/api/auth/login` + `/api/auth/mfa/verify` and pass `Authorization: Bearer` headers (run with `ZTNA_ENABLE_SIMULATOR=true`).
- `dashboard/app.jsx` (`SimulatorConsole`, `TopologyMap`, `DemoBankApp.triggerAttack`): catch `403` simulator-disabled errors and display an informative status notice.

### Verification Test
1. Boot backend with `ZTNA_ENABLE_SIMULATOR` unset -> `POST /api/simulator/run/legitimate` with valid Admin token returns `403`.
2. Boot backend with `ZTNA_ENV=development` and `ZTNA_ENABLE_SIMULATOR=true` -> valid Admin token runs all 6 scenarios (`200`).
3. Boot backend with `ZTNA_ENV=production` and `ZTNA_ENABLE_SIMULATOR=true` -> simulator remains disabled (`403`).

---

## 12. Docker Trusted-Proxy IP Handling and Deployment Implications

### Current Frontend / Deployment Behavior
- `docker-compose.yml` places `ztna-dashboard` (`10.0.1.30`) on `dmz_net` (`10.0.1.0/24`), and `dashboard/server.js` hardcodes `BACKEND_HOST = '127.0.0.1'` (`server.js:13`), which fails container-to-container routing across separate Docker containers (`ztna-dashboard` vs `ztna-controller`) unless configured via env (`ztna-controller`) and `8000` inside Docker.
- In `backend/app/main.py:277-296`, `_resolve_trusted_client_ip` only falls back to `LoginRequest.source_ip` when `request.client.host` is in `("testclient", "127.0.0.1", "::1")`. Any non-loopback peer IP overrides `claimed_ip`, and `_derive_source_zone_from_ip("10.0.1.30")` maps to **`DMZ_PUBLIC`**!

### Required Backend / Deployment Contract
- **Docker Proxy IP Trap**: If `ztna-dashboard` (`10.0.1.30` in `dmz_net`) proxies `/api` to `ztna-controller`, FastAPI will see peer IP `10.0.1.30` -> derive `DMZ_PUBLIC` -> deny **all** `USER_CORPORATE`/`ADMIN_CORE`-restricted endpoints (`403`, including `POL-NET-*`, `POL-SIEM-*`, `POL-SIM-*`, `POL-ADM-*`, `POL-002..006`)!
  - **Deployment options**: Run the Node static/proxy server in `corp_net` / `admin_net` (`10.0.2.x` or `10.0.5.x`) if demoing via proxy, OR configure `ZTNA_CORS_ORIGINS=http://localhost:3050` for direct browser->controller calls on host-mapped ports (note `TestClient`/local `server.js` on host loopback `127.0.0.1` already preserves `req.source_ip`).
- **Required Production Environment Variables (`backend/app/config.py`)**:
  - `ZTNA_ENV=production`
  - `ZTNA_JWT_SECRET=<random >= 32 chars, non-placeholder>` (note `docker-compose.yml` currently sets `ztna_super_secret_enterprise_key_2026_mark2`, which triggers weak-secret warning in dev and **`RuntimeError` startup failure in production**!)
  - `ZTNA_CORS_ORIGINS=<comma-separated explicit origins, e.g. https://soc.example.com>` (production default is `[]`; `"*"` and trailing slashes are rejected by `_validate_cors_origin`).
  - `ZTNA_ENABLE_SIMULATOR=false` (ignored/failed-closed in production even if `true`).

### Verification Test
1. Verify local `127.0.0.1:3050` -> `127.0.0.1:8090` proxy flow passes `LoginRequest.source_ip` (`10.0.2.45` -> `USER_CORPORATE`).
2. Test `ZTNA_ENV=production` with valid `ZTNA_JWT_SECRET` (>=32 chars) and `ZTNA_CORS_ORIGINS=https://soc.example.com` -> confirm startup succeeds and `OPTIONS` preflight allows only the configured origin.

---

## 13. Disposition of `dashboard/src/` vs Active `dashboard/app.jsx`

### Current Frontend State
- **Active runtime**: `dashboard/index.html` (`<script type="text/babel" src="/app.jsx"></script>`) + `dashboard/server.js` (`:3050`) + `dashboard/app.jsx` (used by `run-local.ps1`, `run-local.bat`, and `docker-compose.yml`).
- **Inactive stale tree**: `dashboard/src/` (`vite.config.js` on `:3000` proxying `:8000`, plus `dashboard/src/context/ZtnaContext.jsx` and `dashboard/src/components/*.jsx` hardcoding `http://localhost:8000` with zero Bearer/MFA/ticket logic). However, `dashboard/index.html:12` still loads `/src/index.css`!

### Recommendation
- **Retire `dashboard/src/` JSX/Vite application code** and make `dashboard/app.jsx` + `dashboard/server.js` the single maintained frontend codebase:
  1. Keep/move `dashboard/src/index.css` (e.g., to `dashboard/index.css` and update `dashboard/index.html:12`) before archiving or removing `dashboard/src/components/`, `dashboard/src/context/`, `dashboard/src/App.jsx`, `dashboard/src/main.jsx`, and `dashboard/vite.config.js`.
  2. Avoid updating two parallel React trees—maintaining unauthenticated `:8000` components in `dashboard/src/` invites regressions and security drift.
