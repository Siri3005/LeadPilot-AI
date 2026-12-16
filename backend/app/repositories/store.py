from contextlib import AbstractContextManager, contextmanager
from threading import RLock
from typing import Iterator, Protocol, TypeVar
from uuid import UUID

from app.models.actions import Action, Appointment, Event
from app.schemas.qualification import Run
from app.models.domain import ErrorRecord, Activity, HumanReview, Identity, Lead, Message, Record, WebhookEvent

TABLES = {Action: "follow_ups", Appointment: "meetings", Event: "action_events", Run: "qualification_runs", ErrorRecord: "error_queue", Lead: "leads", Identity: "lead_identities", Message: "messages",
          Activity: "activity_logs", WebhookEvent: "webhook_events", HumanReview: "human_reviews"}
T = TypeVar("T", bound=Record)


class Unavailable(Exception):
    pass


class Session(Protocol):
    def find(self, model: type[T], *, limit: int | None = None, offset: int = 0,
             **filters: object) -> list[T]: ...
    def add(self, record: Record) -> None: ...
    def update(self, lead: Lead | Action | Appointment | HumanReview) -> None: ...


class Repository(Protocol):
    def transaction(self, write: bool = False) -> AbstractContextManager[Session]: ...


class MemorySession:
    def __init__(self, rows: dict[UUID, Record]) -> None:
        self.rows = rows

    def find(self, model: type[T], *, limit: int | None = None, offset: int = 0,
             **filters: object) -> list[T]:
        results = [r for r in self.rows.values() if isinstance(r, model)
                   and all(getattr(r, key) == value for key, value in filters.items())]
        results.sort(key=lambda row: (row.created_at, row.id))
        return results[offset:][:limit]

    def add(self, record: Record) -> None:
        self.rows[record.id] = record

    def update(self, lead: Lead | Action | Appointment | HumanReview) -> None:
        self.rows[lead.id] = lead


class MemoryRepository:
    def __init__(self) -> None:
        self.rows: dict[UUID, Record] = {}
        self.lock = RLock()

    @contextmanager
    def transaction(self, write: bool = False) -> Iterator[Session]:
        with self.lock:
            rows = self.rows.copy()
            yield MemorySession(rows)
            if write:
                self.rows = rows
