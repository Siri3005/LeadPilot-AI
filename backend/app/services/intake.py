from hashlib import sha256
from app.guardrails.intake import RISK, STOP
from app.models.actions import Event
from app.services.policy import supersede
from uuid import UUID

from app.models.domain import (
    Activity, Contact, Enquiry, HumanReview, Identity, Lead, Message, Model,
    Status, WebhookEvent, now,
)
from app.repositories.store import Repository, Session
from app.services.status import change


class EventConflict(Exception):
    pass


class Receipt(Model):
    lead_id: UUID
    event_id: str
    correlation_id: UUID
    outcome: str
    duplicate: bool = False


def receipt(event: WebhookEvent, duplicate: bool = False) -> Receipt:
    return Receipt(lead_id=event.lead_id, event_id=event.event_id,
                   correlation_id=event.correlation_id, outcome=event.outcome, duplicate=duplicate)


def resolve(tx: Session, enquiry: Enquiry) -> tuple[Lead, list[UUID]]:
    keys = {"email": enquiry.contact.email, "phone": enquiry.contact.phone,
            enquiry.source.value: enquiry.external_id}
    matches = set()
    unclaimed = []
    for kind, value in keys.items():
        if value:
            identities = tx.find(Identity, kind=kind, value=value)
            if identities:
                matches.add(identities[0].lead_id)
            else:
                unclaimed.append((kind, value))

    if len(matches) == 1:
        lead = tx.find(Lead, id=next(iter(matches)))[0]
        fields = lead.contact.model_dump()
        for key, value in enquiry.contact.model_dump().items():
            if fields[key] is None:
                fields[key] = value
        lead = lead.model_copy(update={"contact": Contact(**fields), "updated_at": now()})
        tx.update(lead)
    else:
        lead = Lead(contact=enquiry.contact)
        tx.add(lead)
    if len(matches) <= 1:
        for kind, value in unclaimed:
            tx.add(Identity(lead_id=lead.id, kind=kind, value=value))
    return lead, sorted(matches)


def ingest(repo: Repository, enquiry: Enquiry) -> Receipt:
    digest = sha256(enquiry.model_dump_json().encode()).hexdigest()
    with repo.transaction(write=True) as tx:
        existing = tx.find(WebhookEvent, source=enquiry.source.value, event_id=enquiry.event_id)
        if existing:
            if existing[0].fingerprint != digest:
                raise EventConflict
            return receipt(existing[0], duplicate=True)

        lead, candidates = resolve(tx, enquiry)
        conflict = len(candidates) > 1
        outcome = "review" if conflict else "linked" if candidates else "created"
        event = WebhookEvent(lead_id=lead.id, source=enquiry.source, event_id=enquiry.event_id,
                             fingerprint=digest, outcome=outcome)
        tx.add(event)
        tx.add(Message(lead_id=lead.id, webhook_id=event.id,
                       **enquiry.model_dump(exclude={"event_id"})))
        tx.add(Activity(lead_id=lead.id, webhook_id=event.id, correlation_id=event.correlation_id,
                        action="enquiry_received", previous_status=lead.status if outcome == "linked" else None,
                        new_status=lead.status, outcome=outcome))
        supersede(tx, lead.id)
        if conflict:
            for candidate in candidates:
                supersede(tx, candidate)
            tx.add(HumanReview(lead_id=lead.id, webhook_id=event.id,
                               candidates=candidates, reason="identity_conflict"))
            lead = change(tx, lead, Status.HUMAN_REVIEW, event)
        if enquiry.opt_out or STOP.search(enquiry.content):
            if lead.status != Status.OPTED_OUT:
                change(tx, lead, Status.OPTED_OUT, event)
            tx.add(Event(lead_id=lead.id, correlation_id=event.correlation_id, event="consent",
                         details={"marketing":False,"source":enquiry.source.value,"opt_out":True}))
        elif RISK.search(enquiry.content) and not conflict and lead.status != Status.OPTED_OUT:
            tx.add(HumanReview(lead_id=lead.id, webhook_id=event.id, candidates=[], reason="sensitive_input"))
            if lead.status != Status.HUMAN_REVIEW:
                change(tx, lead, Status.HUMAN_REVIEW, event)
        return receipt(event)
