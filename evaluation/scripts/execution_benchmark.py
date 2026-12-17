"""Offline execution of archived V2 facts through the real graph and worker."""

import json
import logging
import os
from collections import Counter
from datetime import UTC, datetime, timedelta
from unittest.mock import patch
from uuid import uuid4

import run
from app.agents.extraction import MockProvider
from app.models.actions import Action, Appointment, Event, Retryable
from app.models.domain import ErrorRecord, HumanReview, Lead, Message
from app.repositories.store import MemoryRepository
from app.schemas.intake import Instagram, Website
from app.schemas.qualification import Run
from app.services.booking import confirm
from app.services.calendar import SimulatedCalendar
from app.services.communication import Choice, render
from app.services.execution import execute
from app.services.handover import Preference, preferences
from app.services.intake import ingest
from app.workflows.qualification import qualify

ARCHIVE = run.BASE / "results/paired-01/predictions.jsonl"


class Clock(datetime):
    at = datetime(2030, 1, 7, 4, tzinfo=UTC)

    @classmethod
    def now(cls, tz=None):
        cls.at += timedelta(microseconds=1)
        return cls.at.astimezone(tz)


class Writer:
    def __init__(self, fail=False):
        self.fail = fail

    def compose(self, result, messages, step):
        if self.fail:
            raise Retryable
        return render(Choice(greeting="Hi", question="next"), result, step), {
            "model": "fixture"
        }


def replay(case: dict, row: dict, fault: bool = False) -> dict:
    key = case["id"]
    repo, cal, writer = MemoryRepository(), SimulatedCalendar(), Writer(fault)
    Clock.at = datetime(2030, 1, 7, 4, tzinfo=UTC)

    def records(model, **filters):
        with repo.transaction() as tx:
            return tx.find(model, **filters)

    def check(condition, label):
        if not condition:
            raise AssertionError(f"{key}: {label}")

    def process(job):
        Clock.at = max(Clock.at, job.due_at)
        return execute(repo, job.id, cal, writer, Clock.at)

    for i, msg in enumerate(case["messages"]):
        mid, email = f"{key}-{i}", key.lower() + "@example.invalid"
        payload = (
            Instagram(message_id=mid, sender_id=key, email=email, text=msg["text"])
            if msg["channel"] == "instagram"
            else Website(
                submission_id=mid, customer_id=key, email=email, message=msg["text"]
            )
        )
        enquiry = payload.enquiry()
        lid = ingest(repo, enquiry).lead_id
        if not i and case["permission"] != "none":
            for flag in [True, False] if case["permission"] == "withdraw" else [True]:
                preferences(
                    repo,
                    lid,
                    Preference(marketing=flag, explicit=True, source=msg["channel"]),
                    uuid4(),
                )
    check(
        len(records(Lead)) == 1 and len(records(Message)) == len(case["messages"]),
        "identity",
    )
    data = {k: row[k] for k in ("evidence", "conflicts", "updated", "ambiguous")}
    data.update(facts=row["fields"], risks=[])
    # Rejected bodies were never stored. Exercise equivalent validation failures.
    unsupported = json.dumps(
        {
            "facts": {"intent": "buy"},
            "evidence": [],
            "risks": [],
            "ambiguous": [],
            "updated": [],
            "conflicts": [],
        }
    )
    provider = MockProvider(
        *([unsupported] * (row["attempts"] - 1)),
        unsupported if row["status"] == "invalid" else json.dumps(data),
    )
    result = qualify(repo, lid, provider, "v2")
    route = result.data.route
    check(route == row["route"], f"route {route} vs {row['route']}")
    check((result.score.grade if result.score else None) == row["grade"], "grade")
    jobs = sorted(records(Action), key=lambda a: a.due_at)
    check([a.kind for a in jobs] == row["actions"], "plan")
    if row["status"] == "bypass":
        check(provider.calls == 0, "guard bypass")
    if row["status"] == "invalid":
        check(provider.calls == 3, "bounded repair")
    outcome = route
    if route == "consultation":
        offer = process(jobs[0])
        check(offer.state == "awaiting_confirmation" and not cal.events, "offer")
        slot = datetime.fromisoformat(offer.payload["slots"][0])
        job = confirm(repo, offer.id, slot, True)
        check(confirm(repo, offer.id, slot, True).id == job.id, "confirmation replay")
        process(job)
        process(job)
        check(
            len(cal.events)
            == len(records(Appointment))
            == len(records(Action, kind="book"))
            == 1,
            "single booking",
        )
        meeting = records(Appointment)[0]
        check(
            meeting.starts_at == slot
            and meeting.status == "booked"
            and meeting.details["provider"] == "simulated"
            and not meeting.details["meet"],
            "meeting",
        )
        for name in ("customer_confirmed", "meeting_confirmed"):
            check(len(records(Event, event=name)) == 1, name)
        outcome = "booked"
    elif route == "follow_up":
        permitted = case["permission"] not in {"none", "withdraw"}
        check(len(jobs) == (2 if permitted else 0), "consent")
        outcome = "no_permission"
        if jobs:
            for job, hours in zip(jobs, (24, 72), strict=True):
                check(
                    job.due_at == result.created_at + timedelta(hours=hours), "schedule"
                )
                early = execute(
                    repo, job.id, cal, writer, job.due_at - timedelta(seconds=1)
                )
                check(early.attempts == 0, "early execution")
            if fault:
                job = jobs[0]
                for attempt in range(1, 4):
                    job = process(job)
                    check(job.attempts == attempt, "retry count")
                    if attempt < 3:
                        check(
                            job.state == "scheduled" and job.due_at > Clock.at,
                            "backoff",
                        )
                check(
                    job.state == "failed" and len(records(ErrorRecord)) == 1,
                    "error queue",
                )
                check(process(jobs[1]).state == "cancelled", "dependent cancellation")
                blocked = records(Event, event="prerequisite_blocked")
                check(
                    len(blocked) == 1 and blocked[0].details["reason"] == "failed",
                    "prerequisite audit",
                )
                outcome = "retry_exhausted"
            else:
                results = [process(job) for job in jobs]
                check(
                    all(a.state == "completed" for a in results), "follow-up execution"
                )
                for job in jobs:
                    process(job)
                sent = records(Event, event="delivered")
                check(len(sent) == 2 and not records(ErrorRecord), "delivery replay")
                for step, event in enumerate(sent, 1):
                    expected_body = render(
                        Choice(greeting="Hi", question="next"), result, step
                    )
                    check(event.details["body"] == expected_body, "approved copy")
                outcome = "followed_up"
    elif route == "clarify":
        check(1 <= len(result.data.questions) <= 2, "questions")
        check(jobs[1].due_at == result.created_at + timedelta(hours=72), "timeout")
        for job in jobs:
            process(job)
        check(records(Event, event="no_reply")[0].details["provisional"], "provisional")
        outcome = "no_reply"
    elif route == "park":
        process(jobs[0])
    elif route == "review":
        check(bool(records(HumanReview, status="open")) and not jobs, "open review")
    elif route == "suppress":
        check(records(Lead)[0].opted_out_at and not jobs, "suppression")
    else:
        raise AssertionError(key)
    expected = {
        "booked": "MEETING_BOOKED",
        "followed_up": "PARKED",
        "park": "PARKED",
        "no_reply": "PARKED",
        "suppress": "OPTED_OUT",
        "review": "HUMAN_REVIEW",
    }
    state = records(Lead)[0].status.value
    check(state == expected.get(outcome, "SCORED"), f"state {state}")
    sent = records(Event, event="delivered")
    check(
        len(sent) == {"booked": 2, "followed_up": 2, "no_reply": 1}.get(outcome, 0),
        "send count",
    )
    before = repo.rows.copy()
    check(ingest(repo, enquiry).duplicate, "webhook replay")
    check(before == repo.rows and len(records(Run)) == 1, "replay changed records")
    return {
        "id": key,
        "route": route,
        "outcome": outcome,
        "state": state,
        "deliveries": len(sent),
        **(
            {
                "copy_mode": "generic"
                if "your earlier enquiry." in sent[0].details["body"]
                else "category"
            }
            if outcome == "followed_up"
            else {}
        ),
        "cross_channel": len({m["channel"] for m in case["messages"]}) > 1,
        "injection": "injection" in case["tags"],
        "replay": True,
        "events": dict(Counter(e.event for e in records(Event))),
        "errors": len(records(ErrorRecord)),
        "jobs": [a.state for a in records(Action)],
    }


def benchmark() -> dict:
    rows = {
        r["id"]: r
        for r in map(json.loads, ARCHIVE.read_bytes().splitlines())
        if r["prompt"] == "v2"
    }
    cases = run.dataset("holdout")
    if set(rows) != {c["id"] for c in cases} or len(rows) != 60:
        raise ValueError("Incomplete archive")
    with (
        patch.dict(
            os.environ,
            LEAD_OUTREACH_LIMIT="6",
            BUSINESS_TZ="Asia/Kolkata",
            START_HOUR="10",
            END_HOUR="18",
            SLOT_MINUTES="30",
            HORIZON_DAYS="14",
        ),
        patch("app.models.domain.datetime", Clock),
        patch("app.workflows.qualification.sleep"),
        patch("app.services.execution.uniform", return_value=0),
    ):
        previous = logging.root.manager.disable
        try:
            run.configure(False)
        finally:
            logging.disable(previous)
        results = [replay(c, rows[c["id"]]) for c in cases]
        fault = replay(next(c for c in cases if c["id"] == "W01"), rows["W01"], True)
    return {
        "source": "paired-01 V2 archived facts and validation fixtures",
        "live": False,
        "outcomes": dict(Counter(r["outcome"] for r in results)),
        "cases": results,
        "separate_fault_probe": fault,
    }


def markdown(report: dict) -> str:
    rows = report["cases"]
    baseline = json.loads((run.BASE / "results/execution-before.json").read_bytes())
    prior = baseline["outcomes"]
    current = report["outcomes"]
    categories = sum(r.get("copy_mode") == "category" for r in rows)
    lines = [
        "# Archived V2 execution benchmark",
        "",
        "Run `python evaluation/scripts/execution_benchmark.py` from the project root with the project environment active.",
        "This regenerates this report and [case results](../results/execution.json).",
        "",
        "Every conversation starts with empty in-memory storage. The production graph validates archived V2 fields and evidence. Raw rejected replies were discarded, so failed attempts use unsupported-fact fixtures. Guarded cases bypass extraction. A fixed clock advances to job deadlines. The production executor uses simulated chat and calendar, deterministic approved wording, and explicit synthetic slot confirmation. No live inference, real outreach or hosted database is involved.",
        "",
        "## Observed outcomes",
        "",
        "| Outcome | Count | Cases |",
        "|---|---:|---|",
    ]
    for name, count in sorted(report["outcomes"].items()):
        ids = ", ".join(r["id"] for r in rows if r["outcome"] == name)
        lines.append(f"| {name} | {count} | {ids} |")
    lines += [
        "",
        (
            f"All {len(rows)} last-webhook replays left storage unchanged. "
            f"{sum(r['cross_channel'] for r in rows)} cross-channel conversations resolved to one lead each. "
            f"Both tagged injection cases were checked ({sum(r['injection'] for r in rows)} cases)."
        ),
        "",
        "Bookings include repeated confirmation and job replay checks. These are predicted consultation routes, including false positives. A simulated booking does not establish buyer conversion. Parked Cold cases use the default nurture-off policy. Clarification silence ends in a provisional grade after 72 hours.",
        "",
        "## Warm delivery comparison",
        "",
        "The [baseline report](execution-before.md) and [original results](../results/execution-before.json) informed this fix. This is a regression replay of the same cases, not independent held-out evidence.",
        "",
        "| Observed outcome | Before | After |",
        "|---|---:|---:|",
        f"| Both messages completed | {prior['followed_up']} | {current['followed_up']} |",
        f"| Blocked by copy policy | {prior['copy_blocked']} | {current.get('copy_blocked', 0)} |",
        f"| No active permission | {prior['no_permission']} | {current['no_permission']} |",
        "",
        f"Of the completed sequences, {categories} used approved category labels. Delivery occurred at 24 and 72 simulated hours. W05, W11 and W13 previously failed on descriptive service text. The revised template never copies free-form qualifiers. Replaying each completed job produced no extra delivery.",
        "",
        "A separate W01 fault probe exhausted three transient attempts with backoff, wrote one error record and delivered nothing. The dependent second job was cancelled with an audited prerequisite failure. It is excluded from the 60 cases. See the [decision analysis](../../docs/reports/evaluation.md) for the live benchmark and confidence results.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    report = benchmark()
    print(report["outcomes"])
    (run.BASE / "reports/execution.md").write_bytes(markdown(report).encode())
    (run.BASE / "results/execution.json").write_bytes(
        (json.dumps(report, indent=2, sort_keys=True) + "\n").encode()
    )
