"""Leased queue with a short claim followed by a fenced execution."""

from datetime import datetime, timedelta
from random import uniform
from uuid import UUID

from app.models.actions import Action, Denied, Permanent, Retryable, Unknown
from app.models.domain import ErrorRecord, Lead, Message, now
from app.models.domain import Status as S
from app.repositories.store import Repository, Session, Unavailable
from app.schemas.qualification import Run
from app.services.booking import execute_booking, offer, one
from app.services.calendar import Calendar
from app.services.communication import QUESTIONS, Choice, Writer, render, send
from app.services.policy import audit, eligible, update
from app.services.scoring import QUESTIONS as CLARIFICATIONS
from app.services.status import change

MAX_ATTEMPTS = 3
EXTERNAL = {"book", "move", "cancel"}


def cancel_dependent(tx: Session, job: Action, reason: str) -> Action:
    audit(tx, job, "prerequisite_blocked", reason=reason, prerequisite_step=1)
    return update(tx, job, "cancelled")


def claim(repo: Repository, key: UUID, at: datetime) -> tuple[Action, bool]:
    with repo.transaction(write=True) as tx:
        a = one(tx, Action, key)
        abandoned = a.state == "processing" and a.lease_until and a.lease_until <= at
        if not abandoned and (a.state != "scheduled" or a.due_at > at):
            return a, False
        if not eligible(tx, a):
            return update(tx, a, "cancelled"), False
        if a.kind == "follow_up" and a.payload["step"] == 2:
            prior = tx.find(Action, action_key=f"{a.lead_id}:{a.revision}:follow_up:1")
            if not prior:
                return cancel_dependent(tx, a, "missing"), False
            first = prior[0]
            if first.state in {"failed", "unknown", "cancelled"}:
                return cancel_dependent(tx, a, first.state), False
            if first.state != "completed":
                return a, False
            delivered = datetime.fromisoformat(
                first.payload.get("delivered_at", first.due_at.isoformat())
            )
            earliest = delivered + timedelta(hours=a.payload.get("spacing", 48))
            if at < earliest:
                return update(tx, a, "scheduled", due_at=earliest), False
        if a.attempts >= MAX_ATTEMPTS:
            return dead(tx, a, "unknown" if a.kind in EXTERNAL else "failed"), False
        payload = a.payload
        if abandoned and a.kind in EXTERNAL:
            payload = dict(payload, uncertain=True)
        claimed = update(
            tx,
            a,
            "processing",
            attempts=a.attempts + 1,
            lease_until=at + timedelta(seconds=90),
            payload=payload,
        )
        audit(tx, claimed, "attempt", kind=a.kind)
        return claimed, True


def dead(tx: Session, a: Action, state: str) -> Action:
    tx.add(
        ErrorRecord(
            lead_id=a.lead_id, correlation_id=a.id, code="action_" + state, attempts=a.attempts
        )
    )
    failed = update(tx, a, state)
    if a.kind == "follow_up" and a.payload.get("step") == 1:
        for job in tx.find(Action, action_key=f"{a.lead_id}:{a.revision}:follow_up:2"):
            if job.state == "scheduled":
                cancel_dependent(tx, job, state)
    return failed


def execute(
    repo: Repository, key: UUID, calendar: Calendar, writer: Writer, at: datetime | None = None
) -> Action:
    at = at or now()
    a, acquired = claim(repo, key, at)
    if not acquired:
        return a
    try:
        if a.kind == "follow_up":
            with repo.transaction() as tx:
                run = one(tx, Run, UUID(a.payload["run"]))
                history = tx.find(Message, lead_id=a.lead_id)
            body, usage = writer.compose(run, history, a.payload["step"])
            approved = {
                render(Choice(question=q, greeting=g), run, a.payload["step"])
                for q in QUESTIONS
                for g in ("Hi", "Hello", "Namaste")
            }
            if body not in approved:
                raise Permanent
        with repo.transaction(write=True) as tx:
            current = one(tx, Action, key)
            if current != a:
                return current
            if not eligible(tx, a):
                return update(tx, a, "cancelled")
            if a.kind in EXTERNAL:
                return execute_booking(tx, a, calendar, at)
            if a.kind == "offer":
                return offer(tx, a, calendar, at)
            lead = one(tx, Lead, a.lead_id)
            if a.kind == "clarify":
                questions = a.payload["questions"]
                if not 1 <= len(questions) <= 2 or not set(questions) <= set(
                    CLARIFICATIONS.values()
                ):
                    raise Permanent
                send(tx, a, " ".join(questions))
            elif a.kind == "follow_up":
                send(tx, a, body, usage)
                if lead.status == S.SCORED:
                    lead = change(tx, lead, S.FOLLOW_UP_SENT)
            elif a.kind == "nurture":
                send(
                    tx,
                    a,
                    "Would you like to revisit your earlier enquiry? You can reply STOP at any time.",
                )
            if a.kind in {"park", "nurture"} or a.payload.get("last"):
                if lead.status in {
                    S.SCORED,
                    S.FOLLOW_UP_SENT,
                    S.AWAITING_CLARIFICATION,
                    S.QUALIFYING,
                }:
                    change(tx, lead, S.PARKED)
                if a.payload.get("incomplete"):
                    run = one(tx, Run, UUID(a.payload["run"]))
                    audit(
                        tx,
                        a,
                        "no_reply",
                        points=run.score.points if run.score else 0,
                        grade="WARM"
                        if run.data.facts.intent == "buy" or run.data.facts.consultation
                        else "COLD",
                        provisional=True,
                    )
            return update(
                tx,
                a,
                "completed",
                payload=dict(a.payload, delivered_at=at.isoformat())
                if a.kind == "follow_up"
                else a.payload,
            )
    except Exception as exc:
        # Roll back any local delivery, then record the outcome independently.
        with repo.transaction(write=True) as tx:
            current = one(tx, Action, key)
            if current != a:
                return current
            ambiguous = isinstance(exc, Unknown) or (
                a.kind in EXTERNAL and not isinstance(exc, (Permanent, Retryable))
            )
            audit(
                tx,
                a,
                "provider_failure",
                classification="unknown" if ambiguous else type(exc).__name__,
            )
            if ambiguous:
                return dead(tx, a, "unknown")
            if (
                isinstance(exc, (Retryable, Unavailable, TimeoutError))
                and a.attempts < MAX_ATTEMPTS
            ):
                delay = 30 * 2 ** (a.attempts - 1) + uniform(0, 10)
                return update(tx, a, "scheduled", due_at=at + timedelta(seconds=delay))
            return dead(tx, a, "failed")


def retry(repo: Repository, key: UUID, operator: UUID) -> Action:
    with repo.transaction(write=True) as tx:
        a = one(tx, Action, key)
        if a.state not in {"failed", "unknown"} or not eligible(tx, a):
            raise Denied
        audit(tx, a, "operator_retry", operator=str(operator))
        return update(
            tx,
            a,
            "scheduled",
            attempts=0,
            due_at=now(),
            payload=dict(
                a.payload, uncertain=a.state == "unknown" or a.payload.get("uncertain", False)
            ),
        )


def poll(repo: Repository, calendar: Calendar, writer: Writer, limit: int = 20) -> int:
    at = now()
    with repo.transaction() as tx:
        due = [
            a
            for a in tx.find(Action)
            if (a.state == "scheduled" and a.due_at <= at)
            or (a.state == "processing" and a.lease_until and a.lease_until <= at)
        ]
    for a in sorted(due, key=lambda item: item.due_at)[:limit]:
        execute(repo, a.id, calendar, writer)
    return min(limit, len(due))
