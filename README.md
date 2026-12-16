# LeadPilot AI

Prewise 48-hour AI Engineer evaluation. The goal is to turn Instagram and website enquiries into qualified CRM leads, follow-ups and consultation bookings with human oversight.

**Phase 1** provides a FastAPI liveness probe and a standalone React development screen. The screen does not query the API. No external accounts or credentials are needed.

## Local setup

Tested toolchain on Windows with Python 3.13, Node.js 24, npm 11 and Git. Run from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
npm.cmd ci --prefix frontend
```

The Python snapshot includes test dependencies. If needed later, copy .env.example to .env locally. Phase 1 does not load it. Never put credentials in client code or VITE_ variables.

Start the API in one terminal.

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open [health](http://127.0.0.1:8000/health) for HTTP 200 and `{"status":"ok"}`. This checks process liveness only. [API docs](http://127.0.0.1:8000/docs) are available locally.

Start the UI from the root in a second terminal.

```powershell
cd frontend
npm.cmd run dev -- --host 127.0.0.1
```

Open the printed URL, normally [localhost](http://127.0.0.1:5173). Stop each server with Ctrl+C.

## Checks from the root

```powershell
Push-Location backend
..\.venv\Scripts\python.exe -m pytest -q
Pop-Location
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
```

## Proposed architecture

1. Channel adapters in API routes normalize Instagram and web events into Pydantic schemas. Deduplicate by source and event ID before processing.
2. LangGraph workflows coordinate Gemini extraction with versioned prompts. Preserve unknown fields. Validate model output before it enters application logic.
3. Deterministic services score Hot, Warm or Cold. Guardrails route sensitive or uncertain cases to review before outbound actions. This keeps scoring reproducible and auditable.
4. Repositories isolate Supabase PostgreSQL storage. Record decisions and action state so retries can avoid duplicate messages and Google Calendar bookings.
5. React, TypeScript and Tailwind CSS will provide the operator interface. Evaluate prompt versions on synthetic fixtures with Pandas and scikit-learn.

Only install integration dependencies when their phase is approved. See [roadmap](ROADMAP.md), [engineering instructions](AGENTS.md) and [AI usage](AI_ASSISTANCE.md).
