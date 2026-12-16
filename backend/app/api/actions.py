import os
from secrets import compare_digest
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Security
from fastapi.security import APIKeyHeader
from pydantic import StrictBool

from app.api.routes import Store, authenticate
from app.models.actions import Action, Appointment, Event
from app.models.domain import HumanReview, Instant, Message, Model, now
from app.schemas.qualification import Run
from app.services.booking import confirm, one, request_change
from app.services.execution import execute, retry
from app.services.handover import Preference, Resolution, preferences, resolve_review

header = APIKeyHeader(name="X-Operator-Key", scheme_name="OperatorKey", auto_error=False)


def operator(value: str | None = Security(header)) -> UUID:
    expected = os.getenv("OPERATOR_KEY", "")
    if len(expected) < 32 or not value or not compare_digest(value.encode(), expected.encode()):
        raise HTTPException(403, "Operator authorization required")
    if expected == os.getenv("LEADPILOT_API_KEY"):
        raise HTTPException(403, "Distinct operator credentials required")
    try:
        return UUID(os.environ["OPERATOR_ID"])
    except (KeyError, ValueError):
        raise HTTPException(503, "Operator identity not configured") from None


Operator = Annotated[UUID, Depends(operator)]
router = APIRouter(prefix="/api/v1", tags=["Actions"], dependencies=[Depends(authenticate)])


class Selection(Model):
    slot: Instant
    confirmed: StrictBool


@router.get("/leads/{lead_id}/actions")
def actions(repo: Store, lead_id: UUID) -> list[Action]:
    with repo.transaction() as tx:
        return tx.find(Action, lead_id=lead_id)


@router.get("/leads/{lead_id}/follow-ups")
def history(repo: Store, lead_id: UUID) -> list[Event]:
    with repo.transaction() as tx:
        return tx.find(Event, lead_id=lead_id, event="delivered")


@router.get("/leads/{lead_id}/availability")
def availability(repo: Store, lead_id: UUID) -> list[Action]:
    """Return unexpired provider offers after the offer job runs."""
    from datetime import datetime

    from app.services.policy import eligible

    with repo.transaction() as tx:
        return [
            a
            for a in tx.find(Action, lead_id=lead_id, kind="offer", state="awaiting_confirmation")
            if datetime.fromisoformat(a.payload["expires"]) > now() and eligible(tx, a)
        ]


@router.get("/leads/{lead_id}/meetings")
def meetings(repo: Store, lead_id: UUID) -> list[Appointment]:
    with repo.transaction() as tx:
        return tx.find(Appointment, lead_id=lead_id)


@router.post("/actions/{key}/execute")
def trigger(repo: Store, key: UUID, request: Request, actor: Operator) -> Action:
    """Execute if due, never bypass a schedule or customer confirmation."""
    return execute(repo, key, request.app.state.calendar, request.app.state.writer)


@router.post("/offers/{key}/confirm")
def select_slot(repo: Store, key: UUID, body: Selection, actor: Operator) -> Action:
    """Record the simulated customer's explicit selection. Returns a queued job."""
    return confirm(repo, key, body.slot, body.confirmed)


@router.post("/meetings/{key}/cancel")
def cancel(repo: Store, key: UUID, actor: Operator) -> Action:
    return request_change(repo, key, True)


@router.post("/meetings/{key}/reschedule")
def reschedule(repo: Store, key: UUID, actor: Operator) -> Action:
    return request_change(repo, key, False)


@router.put("/leads/{lead_id}/preferences")
def consent(repo: Store, lead_id: UUID, body: Preference, actor: Operator) -> Event:
    return preferences(repo, lead_id, body, actor)


@router.get("/actions/failed")
def failures(repo: Store, actor: Operator) -> list[Action]:
    with repo.transaction() as tx:
        return tx.find(Action, state="failed") + tx.find(Action, state="unknown")


@router.post("/actions/{key}/retry")
def retry_failed(repo: Store, key: UUID, actor: Operator) -> Action:
    return retry(repo, key, actor)


@router.get("/reviews/pending")
def pending(repo: Store, actor: Operator) -> list[HumanReview]:
    with repo.transaction() as tx:
        return tx.find(HumanReview, status="open")


@router.get("/reviews/{key}")
def evidence(repo: Store, key: UUID, actor: Operator) -> dict:
    with repo.transaction() as tx:
        review = one(tx, HumanReview, key)
        return dict(
            review=review,
            messages=tx.find(Message, lead_id=review.lead_id),
            qualifications=tx.find(Run, lead_id=review.lead_id),
            resolutions=tx.find(Event, lead_id=review.lead_id, event="resolution"),
        )


@router.post("/reviews/{key}/resolve")
def resolve(repo: Store, key: UUID, body: Resolution, actor: Operator) -> Event:
    return resolve_review(repo, key, body, actor)
