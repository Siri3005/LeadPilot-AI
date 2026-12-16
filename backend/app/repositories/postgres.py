from contextlib import contextmanager
from typing import Iterator

import psycopg
from psycopg import sql
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from app.models.domain import HumanReview, Lead, Record
from app.models.actions import Action, Appointment
from app.repositories.store import TABLES, Session, T, Unavailable


def table(model: type[Record]) -> sql.Identifier:
    return sql.Identifier("leadpilot", TABLES[model])


class PostgresSession:
    def __init__(self, connection: psycopg.Connection) -> None:
        self.db = connection

    def find(self, model: type[T], *, limit: int | None = None, offset: int = 0,
             **filters: object) -> list[T]:
        conditions = sql.SQL(" AND ").join(
            sql.SQL("{} = %s").format(sql.Identifier(key)) for key in filters
        ) if filters else sql.SQL("TRUE")
        query = sql.SQL("SELECT * FROM {} WHERE {} ORDER BY created_at, id LIMIT %s OFFSET %s")
        rows = self.db.execute(query.format(table(model), conditions),
                               [*filters.values(), limit, offset])
        return [model.model_validate(row) for row in rows]

    def add(self, record: Record) -> None:
        data = record.model_dump(mode="json")
        query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            table(type(record)), sql.SQL(", ").join(map(sql.Identifier, data)),
            sql.SQL(", ").join(sql.Placeholder() for _ in data))
        values = [Jsonb(v) if isinstance(v, (dict, list)) else v for v in data.values()]
        self.db.execute(query, values)

    def update(self, lead: Lead | Action | Appointment | HumanReview) -> None:
        if isinstance(lead, Action):
            self.db.execute(
                "UPDATE leadpilot.follow_ups SET status=%s,state=%s,due_at=%s,attempts=%s,"
                "lease_until=%s,payload=%s WHERE id=%s",
                (lead.status, lead.state, lead.due_at, lead.attempts, lead.lease_until,
                 Jsonb(lead.payload), lead.id))
            return
        if isinstance(lead, Appointment):
            self.db.execute("UPDATE leadpilot.meetings SET status=%s,starts_at=%s,details=%s WHERE id=%s",
                            (lead.status, lead.starts_at, Jsonb(lead.details), lead.id))
            return
        if isinstance(lead, HumanReview):
            self.db.execute("UPDATE leadpilot.human_reviews SET status=%s,owner=%s WHERE id=%s",
                            (lead.status, lead.owner, lead.id))
            return
        self.db.execute(
            "UPDATE leadpilot.leads SET contact=%s,status=%s,opted_out_at=%s,updated_at=%s WHERE id=%s",
            (Jsonb(lead.contact.model_dump()), lead.status.value, lead.opted_out_at,
             lead.updated_at, lead.id))


class PostgresRepository:
    def __init__(self, dsn: str) -> None:
        self.dsn = dsn

    @contextmanager
    def transaction(self, write: bool = False) -> Iterator[Session]:
        try:
            with psycopg.connect(self.dsn, row_factory=dict_row, connect_timeout=5) as db:
                if write:
                    db.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
                    db.execute("SET LOCAL lock_timeout = '5s'")
                    db.execute("SELECT pg_advisory_xact_lock(73021001)")
                else:
                    db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                yield PostgresSession(db)
        except psycopg.Error:
            raise Unavailable from None
