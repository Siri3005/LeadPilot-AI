"""One approved synthetic booking, replay and cancellation on a dedicated calendar."""

import argparse
import json
import logging
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from time import sleep
from urllib.parse import urlencode
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
logging.disable(logging.CRITICAL)

from app.agents.extraction import MockProvider
from app.core.config import load_local_config, validate_database_url
from app.models.actions import Action, Appointment, Event
from app.models.domain import now
from app.repositories.postgres import PostgresRepository
from app.schemas.intake import Website
from app.services.booking import confirm, request_change
from app.services.calendar import GoogleCalendar, duration
from app.services.communication import GeminiWriter
from app.services.execution import execute
from app.services.intake import ingest
from app.workflows.qualification import qualify
from psycopg.conninfo import conninfo_to_dict


def require(condition, label):
    if not condition:
        raise SystemExit("Stopped: " + label)
    print("PASS", label, flush=True)


def run(slot: datetime) -> None:
    load_local_config()
    require(
        os.environ.get("GOOGLE_EVENT_APPROVED") == "yes"
        and slot.tzinfo is not None
        and duration() == timedelta(minutes=30),
        "explicit approval and 30-minute slot",
    )
    dsn = os.environ["DATABASE_URL"]
    validate_database_url(dsn, "hosted")
    opts = conninfo_to_dict(dsn)
    target = json.loads((ROOT / "secrets/setup.json").read_text())
    require(
        opts["host"] == target["host"] and opts["user"] == "leadpilot_app." + target["ref"],
        "restricted hosted target",
    )
    repo = PostgresRepository(dsn)
    cal = GoogleCalendar()
    writer = GeminiWriter()
    path = ROOT / "secrets/google-workflow.json"
    if not path.exists():
        with path.open("x") as file:
            json.dump({"tag": uuid4().hex, "slot": slot.isoformat()}, file)
    state = json.loads(path.read_text())
    require(datetime.fromisoformat(state["slot"]) == slot, "stable approved selection")
    tag = state["tag"]

    def overlaps():
        query = urlencode(
            dict(
                timeMin=slot.isoformat(),
                timeMax=(slot + duration()).isoformat(),
                singleEvents="true",
                fields="items(id),nextPageToken",
            )
        )
        page = cal.request("GET", cal.events + "?" + query)
        if not page or page.get("nextPageToken"):
            raise SystemExit("Incomplete calendar readback")
        return [row["id"] for row in page["items"]]

    text = "I urgently want to buy a website this month. Budget INR 80000. I would like a consultation."
    enquiry = Website(submission_id=tag, email=tag + "@example.com", message=text)
    lid = ingest(repo, enquiry.enquiry()).lead_id
    fields = dict(
        service_requirement="website",
        budget_max=80000,
        currency="INR",
        timeline="this month",
        urgency="urgent",
        intent="buy",
        consultation=True,
    )
    fixture = dict(
        facts=fields,
        evidence=[dict(field=k, basis="explicit", quote=text) for k in fields],
        ambiguous=[],
        updated=[],
        conflicts=[],
        risks=[],
    )
    result = qualify(repo, lid, MockProvider(json.dumps(fixture)))
    require(result.data.route == "consultation", "synthetic qualification route")
    with repo.transaction() as tx:
        (offer,) = tx.find(Action, lead_id=lid, kind="offer")
    offer = execute(repo, offer.id, cal, writer)
    require(
        offer.payload.get("provider") == "google"
        and slot in [datetime.fromisoformat(v) for v in offer.payload.get("slots", [])],
        "Google availability and approved slot",
    )
    job = confirm(repo, offer.id, slot, True)
    require(confirm(repo, offer.id, slot, True).id == job.id, "confirmation replay")
    if job.state == "scheduled":
        require(
            now() < slot and set(overlaps()) <= {job.id.hex}, "no unrelated event at approved time"
        )
    booked = execute(repo, job.id, cal, writer)
    require(booked.state == "completed", "booking job completed")
    require(execute(repo, job.id, cal, writer).id == job.id, "booking replay")
    with PostgresRepository(dsn).transaction() as tx:
        (meeting,) = tx.find(Appointment, lead_id=lid)
        require(
            meeting.starts_at == slot
            and meeting.details["provider"] == "google"
            and meeting.details["event_id"] == job.id.hex
            and len(tx.find(Event, action_id=job.id, event="meeting_confirmed")) == 1,
            "one hosted meeting and confirmation",
        )
    if meeting.status == "cancelled":
        require(cal.lookup(job.id.hex) is None, "already cancelled")
        return
    for _ in range(6):
        item = cal.lookup(job.id.hex)
        if item and (item["meet"] or item["conference"] == "failure"):
            break
        sleep(2)
    require(
        item
        and item["start"] == slot
        and item["end"] == slot + duration()
        and overlaps().count(job.id.hex) == 1,
        "Google event readback and unique provider ID",
    )
    if item["meet"] and item["conference"] != "failure":
        with repo.transaction(write=True) as tx:
            (current,) = tx.find(Appointment, id=meeting.id)
            tx.update(
                current.model_copy(
                    update={
                        "details": dict(
                            current.details, meet=item["meet"], conference=item["conference"]
                        )
                    }
                )
            )
        with repo.transaction() as tx:
            (stored,) = tx.find(Appointment, id=meeting.id)
            require(
                stored.details["meet"] == item["meet"], "Google Meet URL confirmed and persisted"
            )
    else:
        raise SystemExit("Meet unavailable or pending. No cancellation until verified.")
    cancel = request_change(repo, meeting.id, True)
    require(execute(repo, cancel.id, cal, writer).state == "completed", "cancellation job")
    with repo.transaction() as tx:
        (stored,) = tx.find(Appointment, id=meeting.id)
        require(
            stored.status == "cancelled" and cal.lookup(job.id.hex) is None,
            "Google and CRM cancellation readback",
        )
    require(job.id.hex not in overlaps(), "test event absent from active calendar")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--approved-slot-and-cancel", required=True, type=datetime.fromisoformat)
    try:
        run(parser.parse_args().approved_slot_and_cancel)
    except Exception as exc:
        raise SystemExit("Verification stopped: " + type(exc).__name__) from None
