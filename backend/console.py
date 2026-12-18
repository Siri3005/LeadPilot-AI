"""Single-process operator console. No public API keys in the browser."""

import asyncio
import json
import os
import re
import secrets
import time
from collections import deque
from contextlib import asynccontextmanager
from copy import deepcopy
from datetime import datetime, timedelta
from uuid import UUID, uuid4

import httpx
from app.agents.extraction import Gemini, MockProvider
from app.api import actions, qualification, routes
from app.core.config import ROOT, load_local_config, validate_database_url
from app.models.actions import Action, Appointment, Denied, Event, Permanent
from app.models.domain import Activity, HumanReview, Lead, Message, now
from app.repositories.postgres import PostgresRepository
from app.repositories.store import MemoryRepository, Unavailable
from app.schemas.intake import Instagram, Website
from app.schemas.qualification import Run
from app.services.calendar import SimulatedCalendar, configured_calendar, duration
from app.services.communication import Choice, GeminiWriter, render
from app.services.context import snapshot
from app.services.execution import poll
from app.services.handover import Preference, preferences
from app.services.intake import EventConflict, ingest
from app.services.policy import eligible, permission
from app.workflows.qualification import qualify
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

ARCHIVE = ROOT / "evaluation/results/paired-01"
CASES = ROOT / "evaluation/datasets/holdout-v1.1.jsonl"
ORIGIN = "http://127.0.0.1:8765"


def lines(path):
    return [json.loads(s) for s in path.read_bytes().splitlines()]


def examples(repo):
    """Use recorded extractions, synthetic display names and simulated intake dates."""
    rows = {
        r["id"]: r for r in lines(ARCHIVE / "predictions.jsonl") if r["prompt"] == "v2"
    }
    cases = {c["id"]: c for c in lines(CASES)}
    ids = [
        "C02",
        "H04",
        "W02",
        "I02",
        "H06",
        "W03",
        "C03",
        "W05",
        "H03",
        "I03",
        "W08",
        "H09",
        "O01",
        "S02",
        "C08",
        "W13",
        "H02",
        "I01",
        "W01",
        "H01",
    ]
    names = [
        "Ira Shah",
        "Noah Park",
        "Tara Rao",
        "Eli Ray",
        "Zoya Khan",
        "Ben Ellis",
        "Riya Sen",
        "Aria Ford",
        "Kiran Das",
        "Ravi Mehta",
        "Ana Silva",
        "Joel Clark",
        "Kim Reed",
        "Theo Lane",
        "Nina Bell",
        "Maya Patel",
        "Leo Brooks",
        "Anika Rao",
        "Ethan Cole",
        "Priya Shah",
    ]
    for idx, (key, name, day) in enumerate(
        zip(
            ids,
            names,
            [13, 12, 12, 10, 9, 9, 9, 8, 7, 6, 6, 5, 5, 5, 5, 3, 2, 1, 0, 0],
            strict=True,
        )
    ):
        c, r = cases[key], rows[key]
        for j, m in enumerate(c["messages"]):
            args = {"email": key.lower() + "@example.invalid"}
            mid = f"{key}-{j}"
            stamp = (
                now() - timedelta(days=day, minutes=(20 - idx) * 3 - j)
            ).isoformat()
            obj = (
                Instagram(
                    message_id=mid,
                    sender_id=key,
                    display_name=name,
                    text=m["text"],
                    timestamp=stamp,
                    **args,
                )
                if m["channel"] == "instagram"
                else Website(
                    submission_id=mid,
                    customer_id=key,
                    name=name,
                    message=m["text"],
                    submitted_at=stamp,
                    **args,
                )
            )
            lid = ingest(repo, obj.enquiry()).lead_id
        if c["permission"] == "grant":
            preferences(
                repo,
                lid,
                Preference(marketing=True, source=m["channel"], explicit=True),
                uuid4(),
            )
        data = {
            k: r[k] for k in ["fields", "evidence", "conflicts", "updated", "ambiguous"]
        }
        data.update(facts=data.pop("fields"), risks=[])
        agent = MockProvider(json.dumps(data))
        agent.model = "archive-v2"
        qualify(repo, lid, agent, "v2")


def workspace(repo, calendar, heartbeat):
    storage = "Isolated memory"
    if isinstance(repo, PostgresRepository):
        # Batch authorized operational rows under one read snapshot, never the error queue.
        local = MemoryRepository()
        with repo.transaction() as db, local.transaction(write=True) as cache:
            for model in (
                Lead,
                Message,
                Activity,
                HumanReview,
                Event,
                Run,
                Action,
                Appointment,
            ):
                for row in db.find(model):
                    cache.add(row)
        repo = local
        storage = "PostgreSQL"
    with repo.transaction() as tx:
        leads = []
        for lead in tx.find(Lead):
            lid = lead.id

            def find(model, lid=lid, **filters):
                return tx.find(model, lead_id=lid, **filters)

            msgs = find(Message)
            runs = find(Run)
            state = snapshot(tx, lid) if msgs else {}
            current = state.get("cached")
            events = find(Event)
            audit = [
                {
                    "at": a.created_at,
                    "type": a.action,
                    "status": a.new_status,
                    "detail": a.outcome,
                }
                for a in find(Activity)
            ]
            audit.extend(
                {
                    "at": r.created_at,
                    "type": "qualification",
                    "status": r.data.route,
                    "detail": f"{r.score.grade or 'Unqualified'} · {r.score.points} points · {r.data.reason}"
                    if r.score
                    else r.data.reason,
                }
                for r in runs
            )
            audit.extend(
                {
                    "at": e.created_at,
                    "type": e.event,
                    "status": e.details.get("decision")
                    or e.details.get("kind")
                    or e.details.get("delivery_status")
                    or e.details.get("classification")
                    or e.event,
                    "detail": e.details.get("body")
                    or e.details.get("note")
                    or (
                        "Opted out"
                        if e.details.get("opt_out")
                        else "Marketing allowed"
                        if e.details.get("marketing")
                        else "Marketing off"
                    )
                    if e.event == "consent"
                    else e.details.get("body") or e.details.get("note") or "",
                }
                for e in events
            )
            jobs = []
            for a in find(Action):
                preview = next(
                    (
                        e.details.get("body")
                        for e in events
                        if e.action_id == a.id and e.event == "delivered"
                    ),
                    None,
                )
                if not preview and a.kind == "follow_up" and current:
                    try:
                        preview = "Sample · " + render(
                            Choice(greeting="Hi", question="scope"),
                            current,
                            a.payload["step"],
                        )
                    except Permanent:
                        pass
                slots = (
                    a.payload.get("slots", [])
                    if a.state == "awaiting_confirmation"
                    and datetime.fromisoformat(a.payload["expires"]) > now()
                    and eligible(tx, a)
                    else []
                )
                jobs.append(
                    {
                        "id": a.id,
                        "kind": a.kind,
                        "state": a.state,
                        "due": a.due_at,
                        "attempts": a.attempts,
                        "slots": slots,
                        "preview": preview or " ".join(a.payload.get("questions", [])),
                    }
                )
            meetings = []
            for a in find(Appointment):
                link = a.details.get("meet") or ""
                meetings.append(
                    {
                        "id": a.id,
                        "start": a.starts_at,
                        "status": a.status,
                        "provider": a.details["provider"],
                        "meet": link
                        if a.status == "booked"
                        and calendar.name == a.details["provider"] == "google"
                        and re.fullmatch(
                            r"https://meet\.google\.com/[a-z]{3}-[a-z]{4}-[a-z]{3}",
                            link,
                        )
                        else None,
                    }
                )
            email = lead.contact.email

            def decision(r):
                data = r.data.model_dump(exclude={"usage", "facts"})
                return dict(
                    **data,
                    facts=r.data.facts.model_dump(
                        exclude={"name", "email", "phone", "missing_critical_fields"}
                    ),
                    score=r.score,
                    confidence=r.confidence if r.score else None,
                    at=r.created_at,
                )

            leads.append(
                {
                    "id": lid,
                    "name": lead.contact.name or "Anonymous",
                    "contact": (email[:1] + "•••@" + email.split("@")[-1])
                    if email
                    else "No email",
                    "status": lead.status,
                    "marketing": permission(tx, lid),
                    "suppressed": bool(lead.opted_out_at),
                    "messages": [
                        {
                            "source": m.source,
                            "text": m.content,
                            "at": m.sent_at or m.created_at,
                        }
                        for m in msgs
                    ],
                    "reviews": [
                        {"id": r.id, "reason": r.reason}
                        for r in find(HumanReview, status="open")
                    ],
                    "run": decision(current) if current else None,
                    "history": [decision(r) for r in runs],
                    "previous": decision(runs[-1]) if runs and not current else None,
                    "jobs": jobs,
                    "meetings": meetings,
                    "audit": sorted(audit, key=lambda a: a["at"], reverse=True),
                }
            )
    return {
        "leads": leads,
        "system": {
            "timestamp": now(),
            "storage": storage,
            "mode": "Persistent CRM" if storage == "PostgreSQL" else "Demo Sandbox",
            "calendar": calendar.name,
            "delivery": "simulated",
            "model": Gemini().model,
            "gemini": bool(os.getenv("GEMINI_API_KEY")),
            "prompt": os.getenv("PROMPT_VERSION", "v2"),
            "timezone": os.getenv("BUSINESS_TZ", "Asia/Kolkata"),
            "minutes": int(duration().total_seconds() / 60),
            "followups": os.getenv("FOLLOWUP_HOURS", "24,72"),
            "worker": heartbeat["state"],
            "last_poll": heartbeat["at"],
        },
    }


class Login(BaseModel):
    password: str = Field(min_length=1, max_length=256)


class SandboxWriter:
    def compose(self, run, messages, step: int) -> tuple[str, dict]:
        choice = Choice(greeting="Hello", question="scope" if step == 1 else "next")
        return render(choice, run, step), {"model": "sandbox-template"}


def create_console(
    password: str,
    *,
    seed=True,
    worker=True,
    persistent=False,
    google=False,
    port=8765,
    ttl=7200,
    public_host: str | None = None,
):
    hosted = public_host is not None
    if hosted and (
        persistent or google or os.getenv("GEMINI_API_KEY")
        or not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.onrender\.com", public_host)
    ):
        raise ValueError("Expected a keyless Render sandbox")
    host = public_host or f"127.0.0.1:{port}"
    origin = ("https://" if hosted else "http://") + host
    cookie = "__Secure-pilot" if hosted else f"pilot_{port}"
    if not 12 <= len(password) <= 256:
        raise ValueError("Choose 12–256 characters")
    if persistent and (seed or worker):
        raise ValueError("Persistent console requires manual execution and no seed")
    if google and (
        not persistent
        or os.getenv("GOOGLE_EVENT_APPROVED") != "yes"
        or os.getenv("CALENDAR_PROVIDER") != "google"
    ):
        raise ValueError("Google mode requires explicit configuration")
    if persistent:
        url = os.environ["DATABASE_URL"]
        validate_database_url(url, os.getenv("LEADPILOT_ENV", "development"))
        repo = PostgresRepository(url)
        routes.authenticate(os.environ["LEADPILOT_API_KEY"])
        actions.operator(os.environ["OPERATOR_KEY"])
    else:
        repo = MemoryRepository()
    cal = configured_calendar() if google else SimulatedCalendar()
    if seed:
        examples(repo)
    def inner(repository, calendar) -> FastAPI:
        instance = FastAPI()
        instance.state.repository = repository
        instance.state.calendar = calendar
        instance.state.writer = SandboxWriter() if hosted else GeminiWriter()
        for mod in [routes, actions, qualification]:
            instance.include_router(mod.router)
        for err in [Denied, EventConflict]:
            instance.add_exception_handler(err, lambda req, exc: JSONResponse({}, 409))
        return instance

    api = inner(repo, cal)
    # Snapshot before any operator actions. Visitors never inherit another session.
    seed_rows = deepcopy(repo.rows) if hosted else {}
    sessions: dict[str, tuple[float, FastAPI]] = {}

    def prune():
        for key, (expiry, _) in list(sessions.items()):
            if expiry <= time.monotonic():
                del sessions[key]

    heartbeat = {"state": "Starting" if worker else "Off", "at": None}

    async def tick():
        while True:
            try:
                prune()
                for instance in [api, *(a for _, a in sessions.values() if a is not api)]:
                    state = instance.state
                    await asyncio.to_thread(poll, state.repository, state.calendar, state.writer)
                heartbeat.update(state="Running", at=now())
            except Exception:  # noqa: BLE001 - report degradation without leaking provider details
                heartbeat.update(state="Degraded")
            await asyncio.sleep(4)

    @asynccontextmanager
    async def lifespan(app):
        task = asyncio.create_task(tick()) if worker else None
        try:
            yield
        finally:
            if task:
                task.cancel()

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.state.inner = api
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=[public_host or "127.0.0.1"])

    @app.get("/healthz")
    def health():
        return {"ok": True}

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return Response(status_code=422)

    @app.exception_handler(Unavailable)
    async def unavailable(request, exc):
        return Response(status_code=503)

    attempts = deque()
    starts = deque()
    writes = deque()

    @app.middleware("http")
    async def gate(request: Request, call_next):
        path = request.url.path
        if request.headers.get("host") != host:
            return Response(status_code=403)
        if path.startswith("/console/"):
            if request.method != "GET" and (
                request.headers.get("origin") != origin
                or request.headers.get("content-type") != "application/json"
            ):
                return Response(status_code=403)
            if path != "/console/login" and not (hosted and path == "/console/demo"):
                prune()
                session = sessions.get(request.cookies.get(cookie))
                if not session:
                    return Response(status_code=401)
                request.state.instance = session[1]
            if hosted and request.method != "GET":
                size = request.headers.get("content-length", "")
                if not re.fullmatch("[0-9]{1,5}", size) or int(size) > 16384:
                    return Response(status_code=413)
                if path.startswith("/console/api/"):
                    t = time.monotonic()
                    while writes and writes[0] <= t - 60:
                        writes.popleft()
                    if len(writes) >= 30:
                        return Response(status_code=429)
                    writes.append(t)
        result = await call_next(request)
        if hosted:
            result.headers["Strict-Transport-Security"] = "max-age=31536000"
        result.headers.update(
            {
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
                "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'",
                "Referrer-Policy": "no-referrer",
            }
        )
        return result

    @app.post("/console/login")
    async def login(body: Login, response: Response):
        t = time.monotonic()
        while attempts and attempts[0] < t - 60:
            attempts.popleft()
        if len(attempts) >= 6:
            raise HTTPException(429)
        if not secrets.compare_digest(password.encode(), body.password.encode()):
            attempts.append(t)
            raise HTTPException(401)
        for key, (_, instance) in list(sessions.items()):
            if instance is api:
                del sessions[key]
        return begin(response, api, ttl)

    def begin(response: Response, instance: FastAPI, lifetime: int):
        token = secrets.token_urlsafe(32)
        sessions[token] = time.monotonic() + lifetime, instance
        response.set_cookie(
            cookie,
            token,
            max_age=lifetime,
            secure=hosted,
            httponly=True,
            samesite="strict",
            path="/console",
        )
        return {"ok": True}

    if hosted:
        @app.post("/console/demo")
        async def demo(request: Request, response: Response):
            prune()
            if request.cookies.get(cookie) in sessions:
                raise HTTPException(409)
            t = time.monotonic()
            while starts and starts[0] <= t - 60:
                starts.popleft()
            if len(starts) >= 6 or sum(a is not api for _, a in sessions.values()) >= 12:
                raise HTTPException(429)
            starts.append(t)
            guest = MemoryRepository()
            guest.rows = deepcopy(seed_rows)
            return begin(response, inner(guest, SimulatedCalendar()), 1200)

    @app.post("/console/logout")
    async def logout(request: Request, response: Response):
        sessions.pop(request.cookies.get(cookie), None)
        response.delete_cookie(cookie, path="/console", secure=hosted)
        return {"ok": True}

    @app.get("/console/workspace")
    def read(request: Request):
        state = request.state.instance.state
        return workspace(state.repository, state.calendar, heartbeat)

    @app.get("/console/evaluation")
    def lab():
        return dict(
            **json.loads((ARCHIVE / "metrics.json").read_bytes()),
            cases=lines(CASES),
            rows=lines(ARCHIVE / "predictions.jsonl"),
        )

    lock = asyncio.Lock()

    @app.api_route("/console/api/{path:path}", methods=["POST", "PUT"])
    async def mutate(path: str, request: Request):
        instance = request.state.instance
        repo = instance.state.repository
        cal = instance.state.calendar
        if not re.fullmatch(
            r"webhooks/(instagram|website)|(?:leads/[a-f0-9-]{36}/(?:qualify|preferences)|actions/[a-f0-9-]{36}/(?:retry|execute)|offers/[a-f0-9-]{36}/confirm|meetings/[a-f0-9-]{36}/(?:cancel|reschedule)|reviews/[a-f0-9-]{36}/resolve)",
            path,
        ):
            raise HTTPException(404)
        if lock.locked():
            raise HTTPException(409)
        async with lock:
            try:
                payload = await request.json()
            except ValueError:
                raise HTTPException(422) from None
            if not isinstance(payload, dict):
                raise HTTPException(422)
            if (
                google
                and path.startswith(("meetings/", "offers/", "actions/"))
                and payload.pop("externalApproval", False) is not True
            ):
                raise HTTPException(403)
            if path.startswith("webhooks/") and not str(
                payload.get("email", "")
            ).lower().endswith("@example.invalid"):
                raise HTTPException(422)
            # A restart with a different provider must not consume a foreign offer/job.
            if path.startswith(("meetings/", "offers/", "actions/")):
                try:
                    key = UUID(path.split("/")[1])
                except ValueError:
                    raise HTTPException(422) from None

                def compatible():
                    with repo.transaction() as tx:
                        records = tx.find(
                            Appointment if path.startswith("meetings/") else Action,
                            id=key,
                        )
                        if not records:
                            return False
                        row = records[0]
                        meta = (
                            row.details if isinstance(row, Appointment) else row.payload
                        )
                        return meta.get("provider", cal.name) == cal.name

                if not await asyncio.to_thread(compatible):
                    raise HTTPException(409)
            headers = {
                "X-API-Key": os.environ["LEADPILOT_API_KEY"],
                "X-Operator-Key": os.environ["OPERATOR_KEY"],
                "Content-Type": "application/json",
            }
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=instance, raise_app_exceptions=False),
                base_url="http://internal",
            ) as client:
                res = await client.request(
                    request.method,
                    "/api/v1/" + path,
                    headers=headers,
                    json=payload,
                )
            if res.status_code >= 400:
                raise HTTPException(res.status_code)
            return {
                k: v
                for k, v in res.json().items()
                if k in {"lead_id", "outcome", "duplicate", "state"}
            }

    app.mount(
        "/", StaticFiles(directory=ROOT / "frontend/dist", html=True, check_dir=False)
    )
    return app


if __name__ == "__main__":
    import argparse
    from getpass import getpass

    import uvicorn
    from dotenv import dotenv_values

    parser = argparse.ArgumentParser()
    parser.add_argument("--persistent", action="store_true")
    parser.add_argument("--google", action="store_true")
    parser.add_argument("--port", type=int, default=8765)
    options = parser.parse_args()
    if options.persistent:
        load_local_config()
    else:
        os.environ.update(
            LEADPILOT_API_KEY=secrets.token_urlsafe(40),
            OPERATOR_KEY=secrets.token_urlsafe(40),
            OPERATOR_ID=str(uuid4()),
            CALENDAR_PROVIDER="simulated",
            GOOGLE_EVENT_APPROVED="no",
            LANGSMITH_TRACING="false",
        )
        os.environ["GEMINI_API_KEY"] = (
            dotenv_values(ROOT / ".env", interpolate=False, encoding="utf-8-sig").get(
                "GEMINI_API_KEY"
            )
            or ""
        )
    password = getpass("Choose a temporary operator passphrase (12–256 chars): ")
    uvicorn.run(
        create_console(
            password,
            seed=not options.persistent,
            worker=not options.persistent,
            persistent=options.persistent,
            google=options.google,
            port=options.port,
        ),
        host="127.0.0.1",
        port=options.port,
        access_log=False,
        proxy_headers=False,
    )
