"""Isolated synthetic cases only. Never poll unrelated leads or contact a real calendar."""

import json
import logging
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
logging.disable(logging.CRITICAL)

from app.agents.extraction import MockProvider
from app.core.config import load_local_config, validate_database_url
from app.models.actions import Action, Appointment, Event, Permanent
from app.models.domain import HumanReview, Lead, Status
from app.repositories.postgres import PostgresRepository
from app.schemas.intake import Website
from app.services.booking import confirm
from app.services.calendar import SimulatedCalendar
from app.services.communication import Choice, GeminiWriter, render
from app.services.execution import claim, execute, retry
from app.services.handover import Preference, Resolution, preferences, resolve_review
from app.services.intake import ingest
from app.workflows.qualification import qualify
from psycopg.conninfo import conninfo_to_dict


class Offline:
    def compose(self, run, messages, step):
        return render(Choice(greeting="Hi", question="scope"), run, step), {"model": "simulated"}


class Failure:
    def compose(self, *args):
        raise Permanent


def report(label: str) -> None:
    print(label, flush=True)


def run(dsn: str, hosted: bool) -> None:
    repo = PostgresRepository(dsn)
    cal = SimulatedCalendar()
    writer = GeminiWriter() if hosted else Offline()
    operator = uuid4()

    def records(model, **filters):
        with repo.transaction() as tx:
            return tx.find(model, **filters)

    def create(case):
        tag = uuid4().hex
        email = tag + "@example.com"
        text = "Website enquiry. INR 80000 this month."
        fields = dict(
            service_requirement="website", currency="INR", budget_max=80000, timeline="this month"
        )
        if case == "hot":
            text += " Urgent. I want to buy."
            fields.update(intent="buy", urgency="urgent")
        elif case == "warm":
            text += " Exploring options."
            fields.update(intent="explore")
        elif case == "cold":
            text, fields = "Just browsing", dict(intent="low")
        elif case == "review":
            text = "Please connect me to a human"
        lid = ingest(repo, Website(submission_id=tag, email=email, message=text).enquiry()).lead_id
        if case == "warm":
            preferences(
                repo, lid, Preference(marketing=True, explicit=True, source="website"), operator
            )
        data = dict(
            facts=fields,
            evidence=[dict(field=k, basis="explicit", quote=text) for k in fields],
            ambiguous=[],
            updated=[],
            conflicts=[],
            risks=[],
        )
        result = qualify(repo, lid, MockProvider(json.dumps(data)))
        assert (
            result.data.route
            == dict(hot="consultation", warm="follow_up", cold="park", review="review")[case]
        )
        return lid, email, records(Action, lead_id=lid)

    lid, _, jobs = create("hot")
    offer = execute(repo, jobs[0].id, cal, writer)
    assert offer.state == "awaiting_confirmation"
    t = datetime.fromisoformat(offer.payload["slots"][0])
    job = confirm(repo, offer.id, t, True)
    assert confirm(repo, offer.id, t, True).id == job.id
    assert execute(repo, job.id, cal, writer).state == "completed"
    assert execute(repo, job.id, cal, writer).state == "completed"
    repo = PostgresRepository(dsn)
    meetings = records(Appointment, lead_id=lid)
    assert len(meetings) == 1 and meetings[0].details["provider"] == "simulated"
    report(
        "PASS hot offer, explicit slot, simulated booking, duplicate replay and independent readback"
    )

    lid, email, jobs = create("warm")
    a, b = jobs
    assert claim(repo, a.id, a.due_at)[1]
    repo = PostgresRepository(dsn)
    assert execute(repo, a.id, cal, writer, a.due_at + timedelta(minutes=2)).state == "completed"
    (delivery,) = records(Event, event="delivered", lead_id=lid)
    assert (
        "website" in delivery.details["body"] and delivery.details["delivery_status"] == "simulated"
    )
    report(
        "PASS abandoned lease recovery, warm simulated delivery, reported tokens "
        + str(delivery.details.get("tokens"))
    )
    ingest(repo, Website(submission_id=uuid4().hex, email=email, message="STOP").enquiry())
    assert records(Action, id=b.id)[0].state == "cancelled"
    report("PASS opt-out cancelled pending second step")
    lid, _, jobs = create("cold")
    execute(repo, jobs[0].id, cal, writer)
    assert records(Lead, id=lid)[0].status == Status.PARKED
    report("PASS cold parking")
    lid, _, _ = create("review")
    (review,) = records(HumanReview, lead_id=lid)
    resolve_review(
        repo, review.id, Resolution(decision="resolve", note="Synthetic handover"), operator
    )
    assert records(HumanReview, id=review.id)[0].status == "resolved"
    report("PASS human escalation, operator resolution")
    lid, email, jobs = create("warm")
    job = execute(repo, jobs[0].id, cal, Failure(), jobs[0].due_at)
    assert job.state == "failed"
    retry(repo, job.id, operator)
    assert execute(repo, job.id, cal, Offline()).state == "completed"
    assert len(records(Event, lead_id=lid, event="delivered")) == 1
    ingest(repo, Website(submission_id=uuid4().hex, email=email, message="STOP").enquiry())
    report("PASS injected failure, atomic error insert, reviewed retry with simulated writer")


if __name__ == "__main__":
    try:
        load_local_config()
        hosted = "--hosted" in sys.argv
        uri = os.environ["DATABASE_URL" if hosted else "TEST_DATABASE_URL"]
        parts = conninfo_to_dict(uri)
        if hosted:
            validate_database_url(uri, "hosted")
            target = json.loads((ROOT / "secrets/setup.json").read_text())
            assert (
                parts["host"] == target["host"]
                and parts["user"] == "leadpilot_app." + target["ref"]
            )
        else:
            assert parts["host"] == "127.0.0.1" and parts["port"] == "55439"
        run(uri, hosted)
    except Exception as exc:
        import traceback

        print(
            "Check stopped", type(exc).__name__, traceback.extract_tb(exc.__traceback__)[-1].lineno
        )
        sys.exit(1)
