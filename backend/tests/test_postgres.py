"""Run only against an explicitly configured, disposable migrated test database."""
import os
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import psycopg
import pytest
from psycopg.conninfo import conninfo_to_dict

from app.models.domain import Activity, HumanReview, Lead, Message, Status, WebhookEvent
from app.repositories.postgres import PostgresRepository
from app.schemas.intake import Instagram, Website
from app.services.intake import EventConflict, ingest
from app.services.status import transition

URL = os.getenv("TEST_DATABASE_URL")
if URL:
    options = conninfo_to_dict(URL)
    if (options.get("host") not in {"127.0.0.1", "localhost", "::1"}
            or {"hostaddr", "service"} & options.keys()
            or URL == os.getenv("DATABASE_URL")):
        pytest.skip("Integration tests require a separate local database", allow_module_level=True)
pytestmark = pytest.mark.skipif(not URL, reason="No isolated TEST_DATABASE_URL")


def test_database_concurrency():
    repo = PostgresRepository(URL)
    key = uuid4().hex
    event = Website(submission_id=key, email=f"{key}@example.com", message="test").enquiry()
    with ThreadPoolExecutor(6) as pool:
        results = list(pool.map(lambda _: ingest(repo, event), range(8)))
    assert sum(not r.duplicate for r in results) == 1
    lead_id = results[0].lead_id
    with pytest.raises(EventConflict):
        ingest(repo, event.model_copy(update={"content": "changed"}))
    with repo.transaction() as tx:
        for model in (Message, Activity, WebhookEvent):
            assert len(tx.find(model, lead_id=lead_id)) == 1
    other = Instagram(message_id=key, sender_id=key, email=event.contact.email, text="STOP").enquiry()
    assert ingest(repo, other).lead_id == lead_id
    with repo.transaction() as tx:
        assert tx.find(Lead, id=lead_id)[0].status == Status.OPTED_OUT
        assert len(tx.find(Message, lead_id=lead_id)) == 2


def test_database_rollback_and_review():
    repo = PostgresRepository(URL)
    lead = Lead(contact={})
    with pytest.raises(RuntimeError):
        with repo.transaction(write=True) as tx:
            tx.add(lead)
            raise RuntimeError
    with repo.transaction() as tx:
        assert tx.find(Lead, id=lead.id) == []
    key = uuid4().hex
    a = Website(submission_id=key, customer_id=key, message="A").enquiry()
    b = Website(submission_id=key+"b", email=f"{key}@example.com", message="B").enquiry()
    ids = {ingest(repo, a).lead_id, ingest(repo, b).lead_id}
    conflict = ingest(repo, b.model_copy(update={"external_id": key, "event_id": key+"c"}))
    with repo.transaction() as tx:
        assert set(tx.find(HumanReview, lead_id=conflict.lead_id)[0].candidates) == ids
    transition(repo, conflict.lead_id, Status.HANDED_OVER)


def test_backend_privileges():
    with psycopg.connect(URL) as db:
        assert db.execute("SELECT row_security_active('leadpilot.leads')").fetchone()[0]
        assert not db.execute("SELECT has_table_privilege('leadpilot.leads','DELETE')").fetchone()[0]


def test_qualification_persistence_and_null_grade():
    from app.agents.extraction import MockProvider
    from app.schemas.qualification import Run
    from app.workflows.qualification import qualify

    repo = PostgresRepository(URL)
    lead = ingest(repo, Website(submission_id=uuid4().hex, message="website").enquiry()).lead_id
    response = ('{"facts":{"service_requirement":"website"},"evidence":'
                '[{"field":"service_requirement","quote":"website","basis":"explicit"}],'
                '"ambiguous":[],"updated":[],"conflicts":[],"risks":[]}')
    first = qualify(repo, lead, MockProvider(response))
    assert first.data.route == "clarify" and first.score.grade is None
    assert qualify(PostgresRepository(URL), lead, MockProvider()) == first
    with repo.transaction() as tx:
        assert len(tx.find(Run, lead_id=lead)) == 1


def test_action_lease_on_postgres():
    from app.agents.extraction import MockProvider
    from app.models.actions import Action, Event
    from app.services.calendar import SimulatedCalendar
    from app.services.communication import GeminiWriter
    from app.services.execution import claim, execute
    from app.workflows.qualification import qualify
    from datetime import timedelta

    repo = PostgresRepository(URL)
    lead = ingest(repo, Website(submission_id=uuid4().hex, message="website").enquiry()).lead_id
    response = ('{"facts":{"service_requirement":"website"},"evidence":'
                '[{"field":"service_requirement","quote":"website","basis":"explicit"}],'
                '"ambiguous":[],"updated":[],"conflicts":[],"risks":[]}')
    qualify(repo, lead, MockProvider(response))
    with repo.transaction() as tx:
        a, = tx.find(Action,lead_id=lead,kind="clarify")
    with ThreadPoolExecutor(2) as pool:
        assert sum(pool.map(lambda _:claim(repo,a.id,a.due_at)[1],range(2)))==1
    another=PostgresRepository(URL)
    assert execute(another,a.id,SimulatedCalendar(),GeminiWriter(),a.due_at+timedelta(minutes=2)).state=="completed"
    with another.transaction() as tx:
        assert len(tx.find(Event,lead_id=lead,event="delivered"))==1
