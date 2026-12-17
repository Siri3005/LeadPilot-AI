# Local operator console

## Startup

From the repository root with the Python environment and Node installed as described in the main README, run this PowerShell command.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\console.ps1
```

The script installs locked frontend dependencies and builds the application. The default -Mode Sandbox starts one foreground FastAPI process with a four-second due-action poller. Use -Mode Persistent for the configured CRM with no poller. Both use the simulated calendar unless a separately authorized persistent session starts with -Google. Neither mode sends real customer messages. Choose a temporary passphrase of 12–256 characters at the masked terminal prompt. Open [the console](http://127.0.0.1:8765) in a browser and enter the same phrase. Ctrl+C stops both server and worker. With an existing build, use `.venv/Scripts/python.exe backend/console.py` directly. Use only fictional names, synthetic messages and addresses ending in @example.invalid.

## Data flow

React Router uses hash navigation. The single origin serves compiled assets and /console endpoints. The typed client refreshes every eight seconds in the sandbox and every 30 seconds in Persistent CRM while visible, discards obsolete reads, disables controls during writes, and refreshes after mutations. A timeout can occur after the server accepted a request. Inspect history and replay the original webhook instead of resubmitting a new one.

Twenty examples are initialized through real ingestion, reconciliation, scoring and action planning. They use selected accepted V2 facts and evidence from the Phase 5 archive, fictional names and deliberately simulated submission dates over 14 days. Their processing time measures local replay. The graph revalidates facts, so results may differ from the archived run. The dashboard uses these CRM records plus new enquiries. The lab always reads the original benchmark, its corrected labels and all raw predictions from disk. Its numbers are independent of the demo workspace.

The default store is memory. No hosted row is fetched. The worker processes due actions, including simulated offers, clarification and parking. It never sweeps unqualified messages. Operators trigger qualification explicitly. Live Gemini uses the ignored local key and can consume quota. Follow-up previews are approved template samples until a delivery event exists. Failed jobs require eligible retry. A scheduled booking becomes confirmed only after execution. The system reports the actual poll heartbeat, not the health of any separate worker.

## Security and persistent mode

The gateway binds to loopback only, by default 127.0.0.1:8765. The optional -Port argument selects a separate cookie name and exact origin. The gateway checks Host, requires an exact Origin and JSON type on writes, provides no cross-origin grants and applies a restrictive content security policy. Six failed logins per minute trigger throttling. A successful login rotates the single two-hour HttpOnly, SameSite Strict session. Logout revokes it. The passphrase and server credentials stay in process. Demo API and operator keys are distinct random values. The gateway forwards allowlisted operations through an internal ASGI client to the normal authenticated FastAPI routers. No general proxy or raw provider responses are exposed. Read projections omit private provider IDs, raw action payloads and the error queue. Contact fields are masked. Messages, evidence and notes are visible to the operator and can contain free text.

The local HTTP cookie is unsuitable for shared machines or the public Internet. A production service needs HTTPS, Secure cookies, per-user identities and authorization, durable audit attribution, pagination, secret management, monitoring and distributed throttling. The snapshot projection reads all authorized operational rows, appropriate only for a small evaluation CRM.

After verifying the configured restricted database and explicit authorization for that target, the optional `--persistent` flag loads the existing backend configuration and uses PostgreSQL. It disables seeds and automatic execution. It can modify persistent records through operator actions. Never use a shared production database for demos. Do not run another worker against that database during a controlled demonstration. Only execute jobs matching the selected provider. Persistent mode defaults to simulation. A separate `--google` flag additionally requires persistent mode, configured Google provider, prior backend event approval, OAuth and a dedicated calendar. It adds a second confirmation and a server-side approval check for calendar and action operations. Do not enable it without separate real-event authorization. The separate [Phase 6.5 verification](../reports/phase-6-5.md) used one approved synthetic event. That approval does not authorize future writes. Google mode requires the server flags CALENDAR_PROVIDER=google and GOOGLE_EVENT_APPROVED=yes as well as -Mode Persistent -Google. Keep approval off outside the scoped run. No browser control can change the provider. The gateway rejects attempts to operate on jobs or appointments belonging to a different provider. The month grid uses actual records in the viewer’s timezone, including cancelled history.

## Checks

```powershell
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend test
```

The Playwright suite expects Windows Edge and a free port 8767. It creates a disposable server and operator session and uses recorded H01 extraction for the matching synthetic input. It checks rendered components and workflows in a real browser. Screenshots are saved under docs/screenshots. Use a different port for any interactive session. Avoid rebuilding while another console is serving the same static bundle. Backend tests live in backend/tests/test_console.py. The PostgreSQL projection test requires a separate loopback test database.
