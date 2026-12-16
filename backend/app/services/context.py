import re
from hashlib import sha256
from uuid import UUID

from app.guardrails.intake import EMAIL, PHONE, redact
from app.models.actions import Event
from app.models.domain import HumanReview, Lead, Message
from app.repositories.store import Session
from app.schemas.intake import normalize_email, normalize_phone
from app.schemas.qualification import Extraction, Facts, Run


def snapshot(tx: Session, lead_id: UUID) -> dict:
    rows = tx.find(Lead, id=lead_id)
    if not rows:
        raise LookupError("Lead not found")
    lead = rows[0]
    messages = tx.find(Message, lead_id=lead_id)
    resumed = tx.find(Event,lead_id=lead_id,event="resumed")
    if resumed:
        messages = [m for m in messages if m.created_at > resumed[-1].created_at]
    if not messages:
        raise LookupError("No messages")
    overrides = tx.find(Event,lead_id=lead_id,event="requalify")
    override = overrides[-1] if overrides and overrides[-1].created_at > messages[-1].created_at else None
    revision = sha256(b"".join(m.id.bytes for m in messages) + (override.id.bytes if override else b"")).hexdigest()
    history = tx.find(Run, lead_id=lead_id)
    reviews = [r for r in tx.find(HumanReview, status="open")
               if r.lead_id == lead_id or lead_id in r.candidates]
    previous = history[-1] if history else None
    cached = next((r for r in history if r.revision == revision), None)
    # A later consent change or a different customer's identity conflict can
    # invalidate a proposal without adding a message to this lead.
    if cached:
        if lead.opted_out_at and cached.data.route != "suppress":
            revision = sha256((revision + ":suppressed").encode()).hexdigest()
        elif (reviews or lead.status in {"HUMAN_REVIEW", "HANDED_OVER", "CLOSED"}):
            if cached.data.route not in {"review", "suppress", "error"}:
                revision = sha256((revision + ":blocked").encode()).hexdigest()
    return dict(lead=lead, messages=messages, revision=revision, reviews=reviews,
                correction=override.details["patch"] if override else {},
                previous=previous, cached=next((r for r in history if r.revision == revision), None))


def context(state: dict) -> dict:
    previous = state["previous"]
    prior = previous.data.facts if previous else Facts()
    messages = state["messages"][-8:]
    name = state["lead"].contact.name
    return {"messages": [redact(redact(m.content, m.contact.name), name)[:1500] for m in messages],
            "previous": {k: redact(str(v), name)[:200] for k, v in prior.model_dump(exclude_none=True).items()
                         if k not in {"name", "email", "phone", "company", "location",
                                      "missing_critical_fields"}}}


def amounts(text: str) -> set[int]:
    found = set()
    for number, unit in re.findall(r"(\d+(?:\.\d+)?)\s*(lakhs?|lacs?|k)?", text.lower().replace(",", "")):
        multiplier = 1000 if unit == "k" else 100000 if unit else 1
        if len(number) < 16:
            found.add(round(float(number) * multiplier))
    return found


def reconcile(state: dict, result: Extraction) -> dict:
    messages = state["context"]["messages"]
    prior = state["previous"]
    values = prior.data.facts.model_dump(exclude_none=True) if prior else {}
    values.update(state["lead"].contact.model_dump(exclude_none=True))
    conflicts = set(result.conflicts)
    for item in result.evidence:
        if not any(item.quote in msg for msg in messages):
            raise ValueError("Unmatched quote")
        if item.field in {"budget_min", "budget_max"}:
            if getattr(result.facts, item.field) not in amounts(item.quote):
                raise ValueError("Unsupported amount")
    new = result.facts.model_dump(exclude_none=True)
    new.pop("missing_critical_fields", None)
    for msg in state["messages"][-8:]:
        for key, pattern, normalize in [("email", EMAIL, normalize_email), ("phone", PHONE, normalize_phone)]:
            for match in pattern.findall(msg.content):
                try:
                    value = normalize(match)
                except ValueError:
                    continue
                if key in values and values[key] != value:
                    conflicts.add(key)
                else:
                    values[key] = value
    for field, value in new.items():
        if field in {"email", "phone"}:
            if values.get(field) != value:
                conflicts.add(field)
            continue
        if field in values and str(values[field]).casefold() != str(value).casefold():
            if field == "name" or field not in result.updated:
                conflicts.add(field)
                continue
        values[field] = value
    if new.get("consultation") and new.get("intent") == "low":
        conflicts.add("intent")
    for field, value in state.get("correction", {}).items():
        values[field] = value
        conflicts.discard(field)
    values.pop("missing_critical_fields", None)
    evidence = [e for e in prior.data.evidence if e.field not in new] if prior else []
    corrected = state.get("correction", {})
    return dict(facts=Facts(**values), conflicts=sorted(conflicts), ambiguous=[x for x in result.ambiguous if x not in corrected],
                updated=result.updated, evidence=evidence + result.evidence, risks=result.risks)
