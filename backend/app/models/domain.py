from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID, uuid4

from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict, Field, model_validator

Instant = Annotated[AwareDatetime, AfterValidator(lambda value: value.astimezone(UTC))]
Confidence = Annotated[float, Field(ge=0, le=1)]


def now() -> datetime:
    return datetime.now(UTC)


class Source(StrEnum):
    INSTAGRAM = "instagram"
    WEBSITE = "website"


class Status(StrEnum):
    NEW = "NEW"
    QUALIFYING = "QUALIFYING"
    AWAITING_CLARIFICATION = "AWAITING_CLARIFICATION"
    SCORED = "SCORED"
    FOLLOW_UP_SENT = "FOLLOW_UP_SENT"
    BOOKING_PENDING = "BOOKING_PENDING"
    MEETING_BOOKED = "MEETING_BOOKED"
    PARKED = "PARKED"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    HANDED_OVER = "HANDED_OVER"
    CLOSED = "CLOSED"
    OPTED_OUT = "OPTED_OUT"


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Contact(Model):
    name: str | None = None
    email: str | None = None
    phone: str | None = None


class Enquiry(Model):
    source: Source
    event_id: str
    external_id: str | None = None
    contact: Contact
    content: str
    sent_at: Instant | None = None
    opt_out: bool = False


class Qualification(Contact):
    company: str | None = None
    location: str | None = None
    service_requirement: str | None = None
    budget_min: int | None = Field(None, ge=0)
    budget_max: int | None = Field(None, ge=0)
    currency: str | None = Field(None, pattern="^[A-Z]{3}$")
    timeline: str | None = None
    decision_authority: bool | None = None
    missing_critical_fields: list[str] | None = None

    @model_validator(mode="after")
    def validate_range(self) -> "Qualification":
        if self.budget_min is not None and self.budget_max is not None:
            if self.budget_min > self.budget_max:
                raise ValueError("Inverted budget")
        return self


class LeadScore(Model):
    grade: Literal["HOT", "WARM", "COLD"]
    reason: str
    signals: list[str]


class Record(Model):
    id: UUID = Field(default_factory=uuid4)
    created_at: Instant = Field(default_factory=now)


class Lead(Record):
    contact: Contact
    owner: UUID | None = None
    status: Status = Status.NEW
    opted_out_at: Instant | None = None
    updated_at: Instant = Field(default_factory=now)


class Related(Record):
    lead_id: UUID


class Identity(Related):
    kind: Literal["email", "phone", "instagram", "website"]
    value: str


class WebhookEvent(Related):
    source: Source
    event_id: str
    fingerprint: str
    correlation_id: UUID = Field(default_factory=uuid4)
    outcome: Literal["created", "linked", "review"]


class Message(Related):
    webhook_id: UUID
    source: Source
    content: str
    sent_at: Instant | None
    opt_out: bool
    external_id: str | None
    contact: Contact


class Activity(Related):
    webhook_id: UUID | None = None
    correlation_id: UUID
    action: str
    previous_status: Status | None
    new_status: Status
    outcome: str


class HumanReview(Related):
    webhook_id: UUID
    reason: str
    candidates: list[UUID]
    status: Literal["open", "resolved"] = "open"
    owner: UUID | None = None


class QualificationRun(Related):
    data: Qualification
    confidence: Confidence | None = None
    score: LeadScore | None = None


class FollowUp(Related):
    due_at: Instant
    status: Literal["pending", "sent", "cancelled"]


class Meeting(Related):
    starts_at: Instant
    status: Literal["pending", "booked", "cancelled"]


class ErrorRecord(Record):
    correlation_id: UUID
    lead_id: UUID | None = None
    code: str
    attempts: int = Field(0, ge=0)
    retry_at: Instant | None = None
