from uuid import UUID, uuid4

from app.models.domain import Activity, Lead, Status as S, WebhookEvent, now
from app.repositories.store import Repository, Session

NEXT = {
    S.NEW: {S.QUALIFYING, S.PARKED},
    S.QUALIFYING: {S.AWAITING_CLARIFICATION, S.SCORED, S.PARKED},
    S.AWAITING_CLARIFICATION: {S.QUALIFYING, S.PARKED},
    S.SCORED: {S.QUALIFYING, S.FOLLOW_UP_SENT, S.BOOKING_PENDING, S.PARKED},
    S.FOLLOW_UP_SENT: {S.BOOKING_PENDING, S.PARKED, S.QUALIFYING},
    S.BOOKING_PENDING: {S.MEETING_BOOKED, S.PARKED},
    S.MEETING_BOOKED: {S.CLOSED, S.PARKED},
    S.PARKED: {S.QUALIFYING, S.CLOSED},
    S.HUMAN_REVIEW: {S.HANDED_OVER, S.CLOSED, S.PARKED, S.QUALIFYING},
    S.HANDED_OVER: {S.CLOSED},
    S.CLOSED: set(),
    S.OPTED_OUT: set(),
}


def automation_allowed(lead: Lead) -> bool:
    return lead.opted_out_at is None and lead.status in {
        S.QUALIFYING, S.AWAITING_CLARIFICATION, S.SCORED, S.FOLLOW_UP_SENT, S.BOOKING_PENDING
    }


def change(tx: Session, lead: Lead, target: S, event: WebhookEvent | None = None) -> Lead:
    allowed = NEXT[lead.status].copy()
    if lead.status != S.OPTED_OUT:
        allowed.add(S.OPTED_OUT)
        if lead.status != S.HUMAN_REVIEW:
            allowed.add(S.HUMAN_REVIEW)
    if target not in allowed:
        raise ValueError("Invalid status transition")
    at = now()
    updated = lead.model_copy(update={"status": target, "updated_at": at,
                                      "opted_out_at": at if target == S.OPTED_OUT else None})
    tx.update(updated)
    tx.add(Activity(lead_id=lead.id, action="status_changed", previous_status=lead.status,
                    new_status=target, outcome="success", webhook_id=event.id if event else None,
                    correlation_id=event.correlation_id if event else uuid4()))
    return updated


def transition(repo: Repository, lead_id: UUID, target: S) -> Lead:
    with repo.transaction(write=True) as tx:
        leads = tx.find(Lead, id=lead_id)
        if not leads:
            raise LookupError("Unknown lead")
        return change(tx, leads[0], target)
