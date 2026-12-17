"""Transactional policy shared by intake, review, scheduling and execution."""

import os
from datetime import datetime, timedelta
from uuid import UUID

from app.models.actions import Action, Denied, Event
from app.models.domain import Status
from app.repositories.store import Session
from app.schemas.qualification import Run
from app.services.context import snapshot

MARKETING = {"follow_up", "nurture"}
OUTREACH = MARKETING | {"clarify", "offer"}
ACTIVE = {"scheduled", "proposed", "processing", "awaiting_confirmation"}


def audit(tx: Session, a: Action, event: str, **details) -> None:
    tx.add(
        Event(lead_id=a.lead_id, action_id=a.id, correlation_id=a.id, event=event, details=details)
    )


def update(tx: Session, a: Action, state: str, **fields) -> Action:
    status = "cancelled" if state == "cancelled" else "sent" if state == "completed" else "pending"
    item = a.model_copy(update=dict(state=state, status=status, lease_until=None) | fields)
    tx.update(item)
    audit(tx, item, state, previous=a.state, attempt=item.attempts)
    return item


def supersede(tx: Session, lead_id: UUID, marketing_only: bool = False) -> None:
    for a in tx.find(Action, lead_id=lead_id):
        if a.state in ACTIVE and a.kind != "cancel" and (not marketing_only or a.kind in MARKETING):
            if a.state == "processing" and a.kind in {"book", "move"}:
                update(tx, a, "unknown")
            else:
                update(tx, a, "cancelled")


def permission(tx: Session, lead_id: UUID) -> bool:
    records = tx.find(Event, lead_id=lead_id, event="consent")
    return bool(records and records[-1].details["marketing"])


def outreach_available(tx: Session, lead_id: UUID, revision: str) -> bool:
    """Read committed deliveries under the same write lock used for sending."""
    try:
        limit = int(os.getenv("LEAD_OUTREACH_LIMIT", "6"))
    except ValueError:
        return False
    sent = tx.find(Event, lead_id=lead_id, event="delivered")
    if sum(e.details.get("revision") == revision for e in sent) >= 3:
        return False
    # Join historical deliveries to jobs. Unknown provenance counts conservatively.
    transactional = {
        job.id
        for job in tx.find(Action, lead_id=lead_id)
        if job.kind in {"book", "move", "cancel"}
        or (job.kind == "offer" and job.payload.get("meeting"))
    }
    return sum(e.action_id not in transactional for e in sent) < limit


def eligible(tx: Session, a: Action) -> bool:
    if a.kind == "cancel":
        return True
    try:
        s = snapshot(tx, a.lead_id)
    except LookupError:
        return False
    if s["lead"].opted_out_at or s["reviews"] or s["revision"] != a.revision:
        return False
    if s["lead"].status in {Status.CLOSED, Status.HUMAN_REVIEW, Status.HANDED_OVER}:
        return False
    if a.kind in MARKETING and not permission(tx, a.lead_id):
        return False
    if a.kind in MARKETING and s["lead"].status in {Status.PARKED, Status.MEETING_BOOKED}:
        return False
    if (
        a.kind in OUTREACH
        and a.state != "awaiting_confirmation"
        and not a.payload.get("meeting")
    ):
        return outreach_available(tx, a.lead_id, a.revision)
    return True


def enqueue(
    tx: Session,
    lead_id: UUID,
    revision: str,
    kind: str,
    suffix: str,
    due: datetime,
    payload: dict,
    proposed: bool = False,
) -> Action:
    key = f"{lead_id}:{revision}:{kind}:{suffix}"
    found = tx.find(Action, action_key=key)
    if found:
        return found[0]
    action = Action(
        lead_id=lead_id,
        revision=revision,
        kind=kind,
        action_key=key,
        due_at=due,
        payload=payload,
        state="proposed" if proposed else "scheduled",
    )
    if not eligible(tx, action):
        raise Denied
    tx.add(action)
    audit(tx, action, "created", kind=kind)
    audit(tx, action, action.state, due=due.isoformat())
    return action


def plan(tx: Session, run: Run) -> list[Action]:
    route, lid, rev = run.data.route, run.lead_id, run.revision
    if route in {"review", "error", "suppress"}:
        return []
    at = run.created_at
    result = []

    def add(kind, delay=timedelta(), seq="1", proposed=False, **extra):
        # Keep the qualification even when no further outreach is allowed.
        if kind in OUTREACH and not outreach_available(tx, lid, rev):
            tx.add(
                Event(
                    lead_id=lid,
                    event="outreach_limited",
                    details={"revision": rev, "kind": kind},
                )
            )
            return
        result.append(
            enqueue(tx, lid, rev, kind, seq, at + delay, {"run": str(run.id), **extra}, proposed)
        )

    if route == "consultation":
        add("offer")
    elif route == "clarify":
        add("clarify", questions=run.data.questions[:2])
        add("park", timedelta(hours=72), incomplete=True)
    elif route == "follow_up" and permission(tx, lid):
        at = max(at, tx.find(Event, lead_id=lid, event="consent")[-1].created_at)
        hours = [int(h) for h in os.getenv("FOLLOWUP_HOURS", "24,72").split(",")]
        if not (1 <= len(hours) <= 2 and hours == sorted(set(hours)) and min(hours) > 0):
            raise Denied
        for n, hour in enumerate(hours, 1):
            add(
                "follow_up",
                timedelta(hours=hour),
                str(n),
                step=n,
                last=n == len(hours),
                spacing=hour - hours[0],
            )
    elif route == "park":
        days = int(os.getenv("NURTURE_DAYS", "0"))
        if days >= 7 and permission(tx, lid):
            add("nurture", timedelta(days=days))
        else:
            add("park")
    return result
