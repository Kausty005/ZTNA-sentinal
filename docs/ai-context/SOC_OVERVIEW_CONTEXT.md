# ZTNA Sentinel — SOC Main Overview Context

## 1. User role and immediate goal

The user is **Member 4 — SOC Dashboard & Integration Testing**. The current milestone is deliberately narrower than the full Member 4 responsibility list:

> Build and polish only the main SOC overview page as a demo, using illustrative static numbers.

This is not the time to implement the incident investigation page, full policy editor, simulator changes, backend integration, live telemetry, authentication integration, or all six end-to-end test scenarios.

The user's normal workflow is:

1. Use ChatGPT to understand the project, plan frontend features and write implementation specifications.
2. Give short, self-contained prompts to Google Antigravity.
3. Implement on the user's own feature branch.

Antigravity prompts should be scoped so each can be completed and reviewed in one pass.

## 2. Repository and branch facts observed during inspection

Repository: `https://github.com/Kausty005/ZTNA-sentinal`

At the time of inspection (8 December 2026), the repository exposed three branches:

| Branch | Observed HEAD | Relationship to `main` | Relevant content |
|---|---|---|---|
| `main` | `d9f89300aa76addb5a37d481a8d86023ff4b2808` | Default branch | Merged Omkar Zero Trust authentication/security foundation |
| `kaustubh` | `ea7c552c18b15bfa12ddc542b2a9c40893d2db2f` | 5 commits ahead and 2 behind `main`; diverged | Large SOC UI redesign, warm-light/dark theme, nftables and micro-segmentation additions |
| `omkar` | `5a0b79b07a32631d5a5296878dbaaf47d1c38750` | 1 commit behind `main`; no unique commits | Its security-foundation changes were merged to `main` through PR #1 |

These are point-in-time observations, not guarantees about the current remote state. Antigravity should re-check the refs before using them.

### How to use `kaustubh`

Use `origin/kaustubh` only as a **read-only visual reference** for the theme and visual treatment. Do not switch to it, merge it, cherry-pick it, copy the full app, or assume its backend/UI work exists on the user's feature branch.

If the remote-tracking ref exists, inspect relevant files with read-only commands such as:

```bash
git show origin/kaustubh:dashboard/src/index.css
git show origin/kaustubh:dashboard/index.html
git show origin/kaustubh:dashboard/app.jsx
```

If `origin/kaustubh` is not present locally, do not change branches or alter the working tree to obtain it. Proceed using the palette summary below and the active branch's existing theme tokens.

## 3. Theme direction to preserve

The Kaustubh branch introduced a **Warm Light default / Obsidian Dark** theme with ember-orange accents. Preserve the theme concept and existing theme toggle rather than creating a new unrelated visual language.

Observed reference values from `kaustubh`:

### Warm Light

- Main background: `#FFFAF5`
- Surface: white / translucent white
- Inset surface: `#FFF5EB`
- Primary orange: `#EA580C`
- Bright orange: `#F97316`
- Light orange: `#FDBA74`
- Soft orange: `#FFEDD5`
- Main text: `#292524`
- Strong text: `#18120E`
- Muted text: `#57534E`
- Safe: `#16A34A`
- Warning: `#EA580C`
- Danger: `#DC2626`

### Obsidian Dark

- Main background: `#09090B`
- Elevated surfaces: dark charcoal / near-black
- Primary orange: `#F97316`
- Bright orange: `#FB923C`
- Light orange: `#FDBA74`
- Main text: `#F5F5F4`
- Muted text: `#A8A29E`
- Safe: `#22C55E`
- Warning: `#FB923C`
- Danger: `#EF4444`

### Typography and visual treatment

- Display / headings: Space Grotesk, falling back to Plus Jakarta Sans.
- General UI: Plus Jakarta Sans.
- Telemetry, IDs, IPs and numeric technical labels: JetBrains Mono.
- Bento-style KPI cards, restrained glass surfaces, subtle orange borders/shadows, fine grid/ambient backgrounds, smooth but restrained motion.
- Keep the result like an enterprise security operations console, not a generic marketing dashboard.
- Keep severity colours meaningful: green for safe/allowed, orange for warning/step-up, red for blocked/critical.

Prefer existing CSS custom properties in the active branch. If those tokens differ or do not exist, map the design to the active branch's tokens or add narrowly scoped overview styles. Do not replace the entire global stylesheet merely to reproduce this palette.

## 4. Important runtime / frontend structure observation

On the inspected `kaustubh` branch:

- `dashboard/index.html` loads `/src/index.css`.
- It also loads React 18 and ReactDOM UMD builds plus Babel Standalone from CDN.
- The page loads `/app.jsx` as a `text/babel` script.
- `dashboard/app.jsx` contains the main app, `ZtnaProvider`, `SocOverview` and the other dashboard sections.
- `dashboard/src/App.jsx` and `dashboard/src/main.jsx` also exist as a Vite-style modular structure, but `index.html` in that branch does not load `src/main.jsx`.

Therefore, **do not assume `dashboard/src/components/SocOverview.jsx` is the active page**. Before editing, Antigravity must inspect the user's currently checked-out branch's `dashboard/index.html`, scripts, `dashboard/app.jsx`, `dashboard/src/App.jsx`, `dashboard/src/main.jsx` and `dashboard/package.json` to identify the actual runtime. The active branch may differ from the inspected Kaustubh branch.

The existing dashboard on Kaustubh has a `SocOverview` component in `dashboard/app.jsx`, with navigation sections for overview, topology, authentication/posture, simulator, policies and reports. Prefer extending the active branch's existing overview component and preserving navigation.

## 5. SOC overview scope

Include only the main overview page with these areas:

1. Page heading and clearly visible `DEMO ENVIRONMENT` indicator.
2. Five KPI cards: total requests, allowed requests, blocked requests, active sessions and average trust score.
3. Historical-looking trust-score trend chart using static sample data.
4. Allowed-versus-blocked traffic chart using static sample data.
5. Threat severity distribution: Critical, High, Medium and Low.
6. Recent security activity table with time, user, source IP, action/resource, decision and trust score.
7. Compact overall security posture summary.

The dashboard must be self-evidently a demonstration. Do not label demo values as live or real-time telemetry. Do not invent real security events or claim that the security engine has generated them.

## 6. Demo data rules

The companion file `SOC_OVERVIEW_DEMO_DATA.json` contains suggested fixed values.

- Use deterministic, centralized sample data; no random values generated during renders.
- KPI arithmetic must reconcile: total requests = allowed + blocked.
- Threat severity values and percentages must reconcile to their stated total.
- Label chart ranges honestly. An 8-hour chart sample should not imply it sums to a 24-hour KPI.
- Use sample timestamps and reserved documentation IP ranges if possible; explicitly mark them as illustrative.
- Do not make API calls or fake WebSocket events for the demo milestone.
- Keep sample values easy to replace with real API payloads later.
- `SOC_OVERVIEW_DEMO_DATA.json` is a **design/reference source**, not automatically a browser-importable runtime module. Place the data in a centralized JS constant/module only if compatible with the active frontend runtime. In a classic Babel script setup, use a constant in the correct loaded script rather than introducing unsupported module imports.

## 7. Strict out-of-scope list

Do not implement or modify:

- Backend APIs, Python files, Docker configuration or network/firewall files.
- Authentication, token/session handling or WebSocket behavior.
- Network topology page.
- Continuous authentication page.
- Policy editor.
- Attack simulator page.
- Security reports page.
- Incident investigation page.
- Full end-to-end scenario testing.
- Dashboard migration from classic Babel script to Vite modules.
- Global navigation redesign.

Only touch the overview-specific implementation and the minimum scoped styling/data files genuinely required.

## 8. Required working method

- Stay on the user's currently checked-out feature branch.
- Never switch branches, merge, cherry-pick, rebase or push.
- Inspect before editing.
- Work in small, sequential steps.
- Make the smallest changes needed for the current prompt.
- Preserve existing features and navigation.
- Do not install a new dependency unless the active project genuinely requires it and the user approves.
- After each step, report changed files and validation performed.
- If the active branch's runtime or structure conflicts with this context, trust the actual checked-out code and adapt without broad refactoring.
