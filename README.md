# LeadPilot AI

[Public repository](https://github.com/Siri3005/LeadPilot-AI) | The demo video and final submission are pending.

A local operator console for a services business that receives Instagram and website enquiries. It connects repeat contacts, extracts buying signals and shows why a lead should get a consultation, follow-up or human review.

**[Submission guide](docs/submission.md)** · [Four-minute demo plan](docs/product/video.md) · [Evidence and gaps](docs/product/requirements.md) · [Evaluation](docs/reports/evaluation.md)

![LeadPilot operator dashboard with synthetic records](docs/screenshots/overview.png)

## One conversation, one next step

A buyer asks about a CRM on Instagram and adds a budget on the website. Copying both messages into a spreadsheet can lose context or trigger two sales calls. LeadPilot keeps both messages under one unambiguous identity and records what led to the next action.

1. FastAPI validates simulated webhooks with Pydantic. Source and event ID protect replay. Shared normalized contact information links channels. Conflicts go to an operator.
2. LangGraph checks consent and risk before Gemini extracts structured facts. Python verifies quotes, handles missing fields and retries repairable failures up to three total attempts.
3. Python scores requirement (20), budget (25), timeline (20), intent (20), authority (10) and contact (5). Confidence is heuristic. Unresolved risk or confidence below 0.55 overrides automation.
4. A transaction stores the decision and eligible jobs. The worker rechecks policy. Reviewers can inspect evidence, add notes and resolve handovers.

| Decision | Default behavior and assumption |
|---|---|
| Hot · 75–100 with purchase or consultation intent | Offer slots. Explicit confirmation and a fresh availability check protect calendar time. Google Calendar and Meet are opt-in. |
| Warm · 40–74 or high score without buying intent | With permission, follow up after 24 and 72 hours to allow a reply between contacts. Messaging is simulated to avoid unintended outreach. |
| Cold · below 40 or explicitly low intent | Park by default to protect sales capacity. Nurture requires configuration and consent. |
| Missing or unsafe | Ask up to two questions to limit friction. Park after 72 hours of silence with a provisional audit grade. Sensitive cases go to review. Opt-out suppresses contact. |

The [rubric](docs/product/rubric.md) defines exceptions. At most three outreach deliveries are permitted per conversation revision and six per stored lead by default. Configure LEAD_OUTREACH_LIMIT consistently across workers. See [counting rules](docs/architecture/actions.md#outreach-ceiling). Some leads deliberately remain ungraded. Real Instagram transport and customer messaging are outside this MVP.

## Architecture

![System architecture](docs/architecture/system.svg)

[Workflow, database and trust diagrams](docs/architecture/diagrams.md) · [Engineering decisions](docs/architecture/decisions.md) · [Calendar safeguards](docs/architecture/calendar.md)

React, TypeScript and Tailwind serve the operator UI. Python, FastAPI, LangGraph and Gemini handle the workflow. Supabase PostgreSQL stores persistent state. Pandas and scikit-learn support evaluation. Pytest and Playwright cover backend and browser behavior.

## Measured results

60 held-out synthetic conversations, 120 paired executions on Gemini 3.1 Flash-Lite. Commercial grades use 40 cases. Routing uses all 60.

| Metric | V1 | V2 |
|---|---:|---:|
| Commercial accuracy | 77.5% | 85.0% |
| Macro F1 | 85.9% | 90.4% |
| Hot recall | 14/15 | 13/15 |
| Hot sent to consultation | 12/15 | 13/15 |
| Correct routes | 80.0% | 88.3% |

V2 improved routing and extraction of present fields. It cost more, missed two Hot grades and exhausted evidence validation four times. All four went to review. Labels were AI-assisted without independent human annotation. [Results and failure analysis](docs/reports/evaluation.md)

[Hosted verification](docs/reports/phase-6-5.md) separately confirmed one customer across two channels, restart persistence, webhook replay protection and one approved Google Meet booking followed by cancellation. No attendees or invitations were involved.

## Run locally

### What a reviewer needs

Start with Demo Sandbox. No account or shared credential is required to inspect the seeded inbox, archived Evaluation Lab, score breakdowns and simulated calendar. The temporary console passphrase is yours to choose. The sandbox resets on restart.

| Optional capability | Supply your own configuration |
|---|---|
| Live qualification and Gemini-selected follow-up copy | Gemini API key in the ignored root environment file. Without it, use the archived examples. |
| Persistent CRM | A separately provisioned PostgreSQL database, restricted login, TLS configuration for hosted use and local API and operator credentials. |
| Real Google Calendar and Meet | Persistent mode plus a Google Cloud OAuth client, consent, dedicated calendar and explicit write authorization. Follow the [calendar runbook](docs/architecture/calendar.md). No past test approval carries over. |
| Simulated Instagram, website and outreach | No Meta or messaging-provider credentials. No customer messages are delivered. |

### Installation

Tested on Windows with PowerShell, Git, Python 3.13, Node 24 and npm 11. Use Edge for browser tests. From a fresh checkout run these commands at the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt -r evaluation/requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

**Demo Sandbox** starts with 20 synthetic examples, temporary storage, an automatic worker and simulated calendar and messaging. Existing examples can be explored without a Gemini key. For new live extractions run the masked [Gemini setup utility](scripts/setup_gemini.py) with `.venv\Scripts\python.exe scripts/setup_gemini.py` to configure the ignored root .env. Live inference can consume quota.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\console.ps1 -Mode Sandbox
```

**Persistent CRM** uses existing records, no seeding and manual job execution. First follow the [database runbook](docs/architecture/database.md) for a restricted login and verified TLS. Configure LEADPILOT_ENV, DATABASE_URL, a random LEADPILOT_API_KEY of at least 32 characters, a distinct OPERATOR_KEY and a stable UUID for OPERATOR_ID privately. Keep Google actions disabled. Never repeat migrations on a provisioned target.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\console.ps1 -Mode Persistent
```

Choose one launch command. It installs locked frontend packages and builds the UI. Choose a temporary 12–256 character passphrase at the masked prompt, open [the console](http://127.0.0.1:8765) and sign in. Check the workspace banner before writing. Stop with Ctrl+C.

The [supplementary offline benchmark](evaluation/reports/execution.md) replays 60 archived V2 cases through simulated execution. The [confidence analysis](docs/reports/evaluation.md#confidence-and-recovery) separates routed cases from confirmed human recovery.

## Offline checks

Use a fresh shell without live test flags or a test database. PostgreSQL integration requires a separate disposable local database. Never point tests at hosted CRM.

```powershell
Push-Location backend
..\.venv\Scripts\python.exe -m pytest -q
Pop-Location
.\.venv\Scripts\python.exe -m pytest evaluation/scripts -q
./.venv/Scripts/python.exe evaluation/scripts/execution_benchmark.py
./.venv/Scripts/python.exe evaluation/scripts/reliability.py
npm.cmd ci --prefix frontend
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend test
```

## Repository guide and security

- [Backend](backend/) and [frontend](frontend/) contain the API, graph, operator console and tests. [Migrations](database/migrations/) define the CRM.
- [Prompts](prompts/README.md), [evaluation](evaluation/README.md) and [scripts](scripts/) contain extraction contracts, reproducible offline analysis and operational utilities.
- [Console architecture](docs/architecture/console.md) covers authentication, workspace boundaries and manual execution. [API guide](docs/architecture/api-guide.md) covers standalone use.
- Keep secrets out of Git and browser builds. Use synthetic data. Operators can read message text. This is a loopback single-operator application. Multi-user access controls, retention policy, production webhook authentication and large-scale pagination remain open.
- Codex assisted with implementation, tests, labels and documentation. See [AI assistance](AI_ASSISTANCE.md), [reflection](docs/reports/reflection.md) and [publication review](docs/reports/publication.md).
