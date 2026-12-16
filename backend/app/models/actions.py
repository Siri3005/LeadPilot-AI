from typing import Literal
from uuid import UUID, uuid4

from pydantic import Field

from app.models.domain import Instant, Related

Kind = Literal["offer", "book", "cancel", "move", "follow_up", "nurture", "clarify", "park"]
State = Literal[
    "proposed",
    "scheduled",
    "processing",
    "awaiting_confirmation",
    "completed",
    "failed",
    "cancelled",
    "unknown",
]


class Action(Related):
    action_key: str
    revision: str
    kind: Kind
    state: State
    due_at: Instant
    attempts: int = 0
    lease_until: Instant | None = None
    status: Literal["pending", "sent", "cancelled"] = "pending"
    payload: dict = {}


class Appointment(Related):
    starts_at: Instant
    status: Literal["booked", "cancelled"]
    details: dict


class Event(Related):
    action_id: UUID | None = None
    correlation_id: UUID = Field(default_factory=uuid4)
    event: str
    details: dict = {}


class Denied(Exception):
    pass


class Retryable(Exception):
    pass


class Permanent(Exception):
    pass


class Unknown(Exception):
    pass
