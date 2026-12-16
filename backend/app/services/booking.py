import os
from datetime import datetime, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

from app.models.actions import (
    Action,
    Appointment,
    Denied,
    Permanent,
    Retryable,
    Unknown,
)
from app.models.domain import Lead, now
from app.models.domain import Status as S
from app.repositories.store import Repository, Session
from app.services.calendar import Calendar, duration, slots
from app.services.communication import send
from app.services.context import snapshot
from app.services.policy import audit, eligible, enqueue, update
from app.services.status import change


def one(tx: Session, model, key: UUID):
    rows = tx.find(model, id=key)
    if not rows:
        raise Denied
    return rows[0]


def offer(tx: Session, a: Action, calendar: Calendar, at: datetime) -> Action:
    if a.payload.get("meeting"):
        original = one(tx, Appointment, UUID(a.payload["meeting"]))
        if original.status != "booked" or original.details["provider"] != calendar.name:
            raise Permanent
    if not a.payload.get("meeting") and tx.find(Appointment, lead_id=a.lead_id, status="booked"):
        raise Permanent
    options = slots(calendar, tx.find(Appointment, status="booked"), at)
    if not options:
        raise Retryable
    zone = ZoneInfo(os.getenv("BUSINESS_TZ", "Asia/Kolkata"))
    labels = ", ".join(t.astimezone(zone).strftime("%d %b %Y %H:%M") for t in options)
    prefix = "Simulated calendar. " if calendar.name == "simulated" else ""
    send(
        tx,
        a,
        f"{prefix}Which consultation time works for you ({zone.key})? {labels}. "
        "Please confirm one time. Availability will be rechecked.",
    )
    payload = dict(
        a.payload,
        slots=[t.isoformat() for t in options],
        provider=calendar.name,
        expires=min(at + timedelta(hours=24), options[-1]).isoformat(),
        duration=int(duration().total_seconds()),
    )
    return update(tx, a, "awaiting_confirmation", payload=payload)


def confirm(repo: Repository, offer_id: UUID, slot: datetime, confirmed: bool) -> Action:
    if confirmed is not True or slot.tzinfo is None:
        raise Denied
    with repo.transaction(write=True) as tx:
        a = one(tx, Action, offer_id)
        if a.kind != "offer":
            raise Denied
        if a.state == "completed":
            job = one(tx, Action, UUID(a.payload["job"]))
            if datetime.fromisoformat(job.payload["slot"]) != slot:
                raise Denied
            return job
        if a.state != "awaiting_confirmation" or not eligible(tx, a):
            raise Denied
        if (
            a.payload.get("meeting")
            and one(tx, Appointment, UUID(a.payload["meeting"])).status != "booked"
        ):
            raise Denied
        if now() >= min(slot, datetime.fromisoformat(a.payload["expires"])) or slot not in [
            datetime.fromisoformat(v) for v in a.payload["slots"]
        ]:
            raise Denied
        kind = "move" if a.payload.get("meeting") else "book"
        job = enqueue(
            tx,
            a.lead_id,
            a.revision,
            kind,
            a.id.hex,
            now(),
            dict(a.payload, slot=slot.isoformat(), confirmed=True),
        )
        audit(tx, job, "customer_confirmed", offer=str(a.id))
        update(tx, a, "completed", payload=dict(a.payload, job=str(job.id)))
        return job


def request_change(repo: Repository, meeting_id: UUID, cancel: bool) -> Action:
    with repo.transaction(write=True) as tx:
        meeting = one(tx, Appointment, meeting_id)
        if cancel:
            existing = tx.find(Action, lead_id=meeting.lead_id, kind="cancel")
            for item in existing:
                if item.payload.get("meeting") == str(meeting_id):
                    return item
        if meeting.status != "booked":
            raise Denied
        revision = (
            ("cancel-" + meeting.id.hex) if cancel else snapshot(tx, meeting.lead_id)["revision"]
        )
        return enqueue(
            tx,
            meeting.lead_id,
            revision,
            "cancel" if cancel else "offer",
            meeting_id.hex + meeting.details["action_id"],
            now(),
            dict(meeting=str(meeting_id), provider=meeting.details["provider"]),
        )


def execute_booking(tx: Session, a: Action, calendar: Calendar, at: datetime) -> Action:
    p = a.payload
    if p["provider"] != calendar.name:
        raise Permanent
    meeting = one(tx, Appointment, UUID(p["meeting"])) if p.get("meeting") else None
    if meeting and meeting.status != "booked":
        raise Permanent
    key = meeting.details["event_id"] if meeting else a.id.hex
    slot = meeting.starts_at if a.kind == "cancel" else datetime.fromisoformat(p["slot"])
    if a.kind != "cancel" and not p.get("confirmed"):
        raise Permanent
    current = calendar.lookup(key)
    if a.kind == "cancel":
        if current or calendar.name == "simulated":
            calendar.write(key, slot, "cancel")
        tx.update(meeting.model_copy(update={"status": "cancelled"}))
        lead = one(tx, Lead, a.lead_id)
        if lead.status == S.MEETING_BOOKED:
            change(tx, lead, S.PARKED)
        audit(tx, a, "meeting_cancelled", meeting=str(meeting.id))
        return update(tx, a, "completed")
    if not meeting and tx.find(Appointment, lead_id=a.lead_id, status="booked"):
        raise Permanent
    if current and not current["cancelled"] and current["start"] == slot:
        result = current
        audit(tx, a, "reconciled")
    else:
        if p.get("uncertain") and calendar.name == "google":
            raise Unknown
        if (a.kind == "move" and not current and calendar.name == "google") or (
            current and not meeting
        ):
            raise Permanent
        if (
            slot <= at
            or at >= datetime.fromisoformat(p["expires"])
            or p["duration"] != duration().total_seconds()
        ):
            raise Permanent
        busy = calendar.busy(slot, slot + duration())
        busy += [
            (m.starts_at, datetime.fromisoformat(m.details["end"]))
            for m in tx.find(Appointment, status="booked")
        ]
        if any(slot < end and slot + duration() > start for start, end in busy):
            raise Permanent
        result = calendar.write(key, slot, a.kind)
    if not result.get("event_id") or result.get("start") != slot:
        raise Unknown
    details = dict(
        event_id=result["event_id"],
        provider=calendar.name,
        end=result["end"].isoformat(),
        meet=result.get("meet"),
        conference=result.get("conference"),
        action_id=str(a.id),
    )
    if meeting:
        meeting = meeting.model_copy(update={"starts_at": slot, "details": details})
        tx.update(meeting)
    else:
        meeting = Appointment(lead_id=a.lead_id, starts_at=slot, status="booked", details=details)
        tx.add(meeting)
        lead = one(tx, Lead, a.lead_id)
        if lead.status in {S.SCORED, S.FOLLOW_UP_SENT}:
            lead = change(tx, lead, S.BOOKING_PENDING)
            change(tx, lead, S.MEETING_BOOKED)
    audit(tx, a, "meeting_confirmed", meeting=str(meeting.id), provider=calendar.name)
    label = "Simulated consultation" if calendar.name == "simulated" else "Consultation"
    send(tx, a, f"{label} confirmed for {slot.isoformat()}.")
    return update(tx, a, "completed", payload=dict(p, meeting=str(meeting.id)))
