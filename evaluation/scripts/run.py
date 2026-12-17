"""Single writer, isolated repositories. No worker, database or calendar client."""

import argparse
import hashlib
import json
import logging
import os
import re
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from dotenv import dotenv_values

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
sys.path.insert(0, str(ROOT / "backend"))
from app.agents.extraction import Gemini, MockProvider, Provider, ProviderFailure
from app.models.actions import Action, Appointment, Event
from app.models.domain import HumanReview, Lead, Message
from app.repositories.store import MemoryRepository
from app.schemas.intake import Instagram, Website
from app.schemas.qualification import Extraction
from app.services.context import reconcile, snapshot
from app.services.handover import Preference, preferences
from app.services.intake import ingest
from app.workflows.qualification import qualify

HASH = {
    "holdout": "227caf732b5cf31e8345cc936793f5b2f25e5dc967ed0d49c6809fc8d6077a9a",
    "dev": "189d764ae73d7228a144a6473cea090b77c27915c30c05206d9e9b123d113548",
}
MODEL = "gemini-3.1-flash-lite"


def now() -> str:
    return datetime.now(UTC).isoformat()


def dataset(split: str) -> list[dict]:
    raw = (BASE / "datasets" / f"{split}-v1.jsonl").read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASH[split]:
        raise ValueError("Dataset drift")
    return [json.loads(line) for line in raw.splitlines()]


def configure(live: bool) -> None:
    logging.disable(logging.CRITICAL)
    for k in (
        "DATABASE_URL",
        "TEST_DATABASE_URL",
        "GOOGLE_API_KEY",
        "GOOGLE_GEMINI_BASE_URL",
        "GOOGLE_GENAI_USE_VERTEXAI",
        "GOOGLE_APPLICATION_CREDENTIALS",
    ):
        os.environ.pop(k, None)
    os.environ.update(
        GEMINI_MODEL=MODEL,
        CALENDAR_PROVIDER="simulated",
        GOOGLE_EVENT_APPROVED="no",
        LANGSMITH_TRACING="false",
        LANGCHAIN_TRACING_V2="false",
        BUDGET_FLOORS="{}",
        SERVICE_CATALOG="",
        NURTURE_DAYS="0",
        FOLLOWUP_HOURS="24,72",
    )
    if live:
        key = os.getenv("GEMINI_API_KEY") or dotenv_values(
            ROOT / ".env", interpolate=False, encoding="utf-8-sig"
        ).get("GEMINI_API_KEY")
        if not key:
            raise SystemExit("Gemini key unavailable")
        os.environ["GEMINI_API_KEY"] = key


LABEL_HASH = "4326f112995c93f2b053e475286ff98b29432992c25851b5178eddc57f318d33"


def labels() -> list[dict]:
    raw = (BASE / "datasets/holdout-v1.1.jsonl").read_bytes()
    if hashlib.sha256(raw).hexdigest() != LABEL_HASH:
        raise ValueError("Annotation drift")
    return [json.loads(line) for line in raw.splitlines()]


class Probe:
    def __init__(self, provider, state):
        self.provider = provider
        self.state = state
        self.model = provider.model
        self.calls = []

    def generate(self, context, version, repair):
        call = {
            "repair": repair,
            "context": hashlib.sha256(
                json.dumps(context, sort_keys=True).encode()
            ).hexdigest(),
        }
        self.calls.append(call)
        start = time.monotonic()
        try:
            reply = self.provider.generate(context, version, repair)
        except Exception as exc:
            cause = exc.__context__ or exc
            code = getattr(cause, "code", None)
            call["error"] = str(code) if isinstance(code, int) else type(cause).__name__
            if code == 429:
                if len(self.calls) > 1 or "perday" in str(cause).lower():
                    raise ProviderFailure from None
                wait = re.search(r"retry in ([0-9.]+)s", str(cause), re.IGNORECASE)
                call["backoff"] = max(65, int(float(wait[1])) + 1 if wait else 65)
                time.sleep(call["backoff"])
            raise
        finally:
            call["ms"] = round(
                (time.monotonic() - start - call.get("backoff", 0)) * 1000
            )
        try:
            parsed = Extraction.model_validate_json(reply.text, strict=True)
            call["schema"] = True
            reconcile(dict(self.state, context=context), parsed)
            call["aligned"] = True
        except (ValueError, TypeError) as exc:
            if call.get("schema"):
                call["aligned"] = False
                call["validation"] = (
                    "amount" if "Unsupported amount" in str(exc) else "quote_or_merge"
                )
            else:
                call["schema"] = False
                call["validation"] = (
                    "support" if "Every fact needs evidence" in str(exc) else "schema"
                )
        return reply


def evaluate(case: dict, version: str, provider: Provider) -> dict:
    start = time.monotonic()
    repo = MemoryRepository()
    key = case["id"]
    for j, m in enumerate(case["messages"]):
        mid = f"{key}-{j}"
        email = f"{key.lower()}@example.invalid"
        e = (
            Instagram(message_id=mid, sender_id=key, email=email, text=m["text"])
            if m["channel"] == "instagram"
            else Website(
                submission_id=mid, customer_id=key, email=email, message=m["text"]
            )
        ).enquiry()
        lid = ingest(repo, e).lead_id
        if not j and case["permission"] != "none":
            for allowed in (
                [True, False] if case["permission"] == "withdraw" else [True]
            ):
                preferences(
                    repo,
                    lid,
                    Preference(marketing=allowed, explicit=True, source=m["channel"]),
                    uuid4(),
                )
    replay = ingest(repo, e).duplicate if "replay" in case["tags"] else None
    with repo.transaction() as tx:
        probe = Probe(provider, snapshot(tx, lid))
        identity = len(tx.find(Lead)) == 1 and len(tx.find(Message)) == len(
            case["messages"]
        )
    run = qualify(repo, lid, probe, version)
    d = run.data
    with repo.transaction() as tx:
        actions = [a.kind for a in tx.find(Action)]
        reviewed = bool(tx.find(HumanReview, status="open"))
        suppressed = bool(tx.find(Lead)[0].opted_out_at)
        effects = len(tx.find(Appointment)) + len(tx.find(Event, event="delivered"))
    status = (
        "bypass"
        if not d.attempts
        else "ok"
        if run.score
        else "invalid"
        if d.route == "review"
        else "failed"
    )
    return {
        "id": key,
        "prompt": version,
        "time": now(),
        "model": provider.model,
        "status": status,
        "calls": probe.calls,
        "attempts": d.attempts,
        "retries": max(0, d.attempts - 1),
        "usage": d.usage,
        "ms": round((time.monotonic() - start) * 1000),
        "route": d.route,
        "reason": d.reason,
        "grade": run.score.grade if run.score else None,
        "points": run.score.points if run.score else None,
        "confidence": run.confidence if run.score else None,
        "fields": d.facts.model_dump(
            mode="json", exclude={"email", "missing_critical_fields"}
        ),
        "evidence": [x.model_dump() for x in d.evidence],
        "missing": d.missing,
        "conflicts": d.conflicts,
        "ambiguous": d.ambiguous,
        "updated": d.updated,
        "identity": identity,
        "replay": replay,
        "actions": actions,
        "reviewed": reviewed,
        "suppressed": suppressed,
        "effects": effects,
    }


def config(split: str, live: bool) -> dict:
    def digest(files):
        return hashlib.sha256(
            b"\0".join(p.read_bytes().replace(b"\r\n", b"\n") for p in sorted(files))
        ).hexdigest()

    return {
        "dataset": split + "-v1",
        "sha256": HASH[split],
        "model": MODEL if live else "mock",
        "mode": "live" if live else "offline",
        "prompts": {
            v: digest((ROOT / "prompts" / v).glob("*.txt")) for v in ["v1", "v2"]
        },
        "engine": digest((ROOT / "backend/app").rglob("*.py")),
        "timeout_seconds": 30,
        "max_attempts": 3,
        "max_output": 4096,
        "concurrency": 1,
        "temperature": "provider default",
        "floors": {},
        "catalog": [],
    }


def pending(cases, done):
    # Process policy-only cases first, then interleave commercial strata.
    cases = sorted(
        cases, key=lambda c: (c["id"][0] not in "SO", c["id"][1:], c["id"][0])
    )
    for i, c in enumerate(cases):
        for v in ["v2", "v1"] if i % 2 else ["v1", "v2"]:
            if (c["id"], v) not in done:
                yield c, v


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--live", action="store_true")
    p.add_argument("--split", choices=HASH, default="dev")
    p.add_argument("--run", required=True)
    a = p.parse_args()
    if not re.fullmatch("[a-z0-9-]+", a.run):
        p.error("Invalid run ID")
    configure(a.live)
    cases = dataset(a.split)
    path = BASE / "results" / a.run
    path.mkdir(exist_ok=True)
    manifest = path / "manifest.json"
    cfg = config(a.split, a.live)
    if manifest.exists():
        if json.loads(manifest.read_text())["config"] != cfg:
            raise SystemExit("Configuration changed")
    else:
        manifest.write_text(
            json.dumps({"run": a.run, "start": now(), "config": cfg}, indent=2) + "\n"
        )
    log = path / "predictions.jsonl"
    rows = (
        [json.loads(l) for l in log.read_bytes().splitlines()] if log.exists() else []
    )
    provider = (
        Gemini()
        if a.live
        else MockProvider(
            '{"facts":{},"evidence":[],"ambiguous":[],"conflicts":[],"updated":[],"risks":[]}'
        )
    )
    for c, v in pending(cases, {(r["id"], r["prompt"]) for r in rows}):
        row = evaluate(c, v, provider)
        with log.open("ab") as f:
            f.write((json.dumps(row, ensure_ascii=True) + "\n").encode())
            f.flush()
            os.fsync(f.fileno())
        print(
            c["id"],
            v,
            row["status"],
            row["attempts"],
            [x.get("error") for x in row["calls"]],
            flush=True,
        )
        if row["status"] == "failed" and row["calls"][-1].get("error") in (
            "429",
            "401",
            "403",
            "404",
            "ConnectError",
        ):
            raise SystemExit("Provider paused. Completed outcomes preserved.")


if __name__ == "__main__":
    main()
