from typing import Literal
from uuid import UUID

from pydantic import Field, StrictBool

from app.models.actions import Denied, Event
from app.models.domain import Activity, HumanReview, Lead, Model, now
from app.models.domain import Status as S
from app.repositories.store import Repository
from app.schemas.qualification import Facts
from app.services.booking import one
from app.services.context import snapshot
from app.services.policy import enqueue, plan, supersede
from app.services.scoring import QUESTIONS, missing, score
from app.services.status import change


class Preference(Model):
    marketing: StrictBool
    source: Literal["website", "instagram", "operator_record"]
    explicit: StrictBool
    opt_out: StrictBool = False


def preferences(repo: Repository, lid: UUID, body: Preference, operator: UUID) -> Event:
    with repo.transaction(write=True) as tx:
        lead = one(tx, Lead, lid)
        if body.marketing and (not body.explicit or body.opt_out):
            raise Denied
        event = Event(
            lead_id=lid, event="consent", details=dict(body.model_dump(), operator=str(operator))
        )
        tx.add(event)
        if body.opt_out:
            supersede(tx, lid)
            if not lead.opted_out_at:
                change(tx, lead, S.OPTED_OUT)
        elif not body.marketing:
            supersede(tx, lid, marketing_only=True)
        elif lead.opted_out_at:
            # The only exit from opt-out requires recorded affirmative consent.
            tx.update(
                lead.model_copy(update=dict(status=S.PARKED, opted_out_at=None, updated_at=now()))
            )
            tx.add(
                Activity(
                    lead_id=lid,
                    action="status_changed",
                    previous_status=S.OPTED_OUT,
                    new_status=S.PARKED,
                    outcome="success",
                    correlation_id=event.correlation_id,
                )
            )
            tx.add(Event(lead_id=lid, event="resumed", correlation_id=event.correlation_id))
        else:
            s = snapshot(tx, lid)
            if s["cached"] and s["cached"].data.route == "follow_up" and not s["reviews"]:
                plan(tx, s["cached"])
        return event


class Resolution(Model):
    decision: Literal["approve", "reject", "correct", "clarify", "requalify", "park", "resolve"]
    note: str = Field(min_length=3, max_length=500)
    correction: Facts | None = None


def resolve_review(repo: Repository, key: UUID, body: Resolution, operator: UUID) -> Event:
    with repo.transaction(write=True) as tx:
        review = one(tx, HumanReview, key)
        lid = review.lead_id
        s = snapshot(tx, lid)
        lead, run = s["lead"], s["cached"]
        if review.status != "open" or not body.note.strip():
            raise Denied
        decision = body.decision
        manual = decision in {"resolve", "park", "reject"}
        if not manual and (
            review.candidates
            or lead.opted_out_at
            or len(s["reviews"]) != 1
            or lead.status != S.HUMAN_REVIEW
            or s["messages"][-1].webhook_id != review.webhook_id
        ):
            raise Denied
        before = run.data.facts if run else Facts(**lead.contact.model_dump())
        patch = body.correction.model_dump(exclude_unset=True) if body.correction else {}
        if set(patch) & {"email", "phone", "name", "missing_critical_fields"} or bool(patch) != (
            decision == "correct"
        ):
            raise Denied
        try:
            after = Facts(**(before.model_dump() | patch))
        except ValueError:
            raise Denied from None
        tx.update(review.model_copy(update=dict(status="resolved", owner=operator)))
        details = dict(
            operator=str(operator),
            note=body.note,
            decision=decision,
            review=str(key),
            reason=review.reason,
            before=before.model_dump(),
            after=after.model_dump(),
            previous_status=lead.status.value,
        )
        event = Event(lead_id=lid, event="resolution", details=details)
        tx.add(event)
        supersede(tx, lid)
        if lead.opted_out_at or len(s["reviews"]) > 1:
            return event
        if manual:
            if lead.status == S.HUMAN_REVIEW:
                change(tx, lead, S.PARKED if decision == "park" else S.HANDED_OVER)
            return event
        lead = change(tx, lead, S.QUALIFYING)
        if decision in {"correct", "requalify"}:
            tx.add(
                Event(lead_id=lid, event="requalify", details=dict(revision=str(key), patch=patch))
            )
            return event
        if not run or run.data.route not in {"review", "error"}:
            raise Denied
        gaps = missing(after)
        rev = snapshot(tx, lid)["revision"]
        if (
            decision == "approve"
            and not gaps
            and score(after).grade == "HOT"
            and not run.data.conflicts
        ):
            if review.reason != "Ambiguity or commercial fit needs review":
                raise Denied
            change(tx, lead, S.SCORED)
            enqueue(tx, lid, rev, "offer", key.hex, now(), dict(review=str(key)))
        else:
            if not gaps or review.reason in {"identity_conflict", "sensitive_input"}:
                raise Denied
            change(tx, lead, S.AWAITING_CLARIFICATION)
            enqueue(
                tx,
                lid,
                rev,
                "clarify",
                key.hex,
                now(),
                dict(questions=[QUESTIONS[g] for g in gaps[:2]]),
            )
        return event
