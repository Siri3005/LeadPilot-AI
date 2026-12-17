"""Read-only audit of the single approved calendar smoke run. No sensitive output."""

import json
import os
import sys
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.models.domain import Activity, Message, WebhookEvent
from app.schemas.qualification import Run
from verify_google_booking import (
    ROOT,
    Action,
    Appointment,
    Event,
    GoogleCalendar,
    PostgresRepository,
    conninfo_to_dict,
    datetime,
    duration,
    load_local_config,
    require,
    validate_database_url,
)


def audit():
    load_local_config()
    uri = os.environ["DATABASE_URL"]
    validate_database_url(uri, "hosted")
    opts = conninfo_to_dict(uri)
    target = json.loads((ROOT / "secrets/setup.json").read_text())
    require(
        opts["host"] == target["host"] and opts["user"] == "leadpilot_app." + target["ref"],
        "hosted target",
    )
    state = json.loads((ROOT / "secrets/google-workflow.json").read_text())
    slot = datetime.fromisoformat(state["slot"])
    with PostgresRepository(uri).transaction() as tx:
        (webhook,) = tx.find(WebhookEvent, source="website", event_id=state["tag"])
        lid = webhook.lead_id
        actions = tx.find(Action, lead_id=lid)
        events = tx.find(Event, lead_id=lid)
        activities = tx.find(Activity, lead_id=lid)
        (meeting,) = tx.find(Appointment, lead_id=lid)
        (run,) = tx.find(Run, lead_id=lid)
        require(
            len(tx.find(Message, lead_id=lid)) == 1 and run.data.route == "consultation",
            "one synthetic enquiry and one consultation decision",
        )
        require(
            [a.kind for a in actions] == ["offer", "book", "cancel"]
            and all(a.state == "completed" for a in actions),
            "exactly three completed jobs",
        )
        for action in actions:
            history = [
                e.event
                for e in events
                if e.action_id == action.id and e.correlation_id == action.id
            ]
            require(
                all(
                    label in history
                    for label in ("created", "scheduled", "processing", "attempt", "completed")
                ),
                action.kind + " correlated lifecycle",
            )
        require(
            all(
                sum(e.event == label for e in events) == 1
                for label in (
                    "customer_confirmed",
                    "meeting_confirmed",
                    "meeting_cancelled",
                    "awaiting_confirmation",
                )
            ),
            "unique offer, confirmation, booking and cancellation audit",
        )
        require(
            [a.new_status.value for a in activities]
            == ["NEW", "QUALIFYING", "SCORED", "BOOKING_PENDING", "MEETING_BOOKED", "PARKED"],
            "lead activity sequence",
        )
        require(
            all(a.correlation_id == webhook.correlation_id for a in activities[:3]),
            "inbound and qualification correlation",
        )
        key = actions[1].id.hex
        require(
            meeting.status == "cancelled"
            and meeting.starts_at == slot
            and meeting.details["provider"] == "google"
            and meeting.details.get("meet")
            and meeting.details["event_id"] == key
            and [e.details["delivery_status"] for e in events if e.event == "delivered"]
            == ["simulated", "simulated"],
            "one cancelled Google meeting with retained conference and simulated messages only",
        )
        print("Action events", len(events), "lead activities", len(activities))
    cal = GoogleCalendar()
    query = urlencode(
        dict(
            timeMin=slot.isoformat(),
            timeMax=(slot + duration()).isoformat(),
            singleEvents="true",
            fields="items(id),nextPageToken",
        )
    )
    result = cal.request("GET", cal.events + "?" + query)
    require(
        not result.get("nextPageToken")
        and all(row["id"] != key for row in result["items"])
        and cal.lookup(key) is None,
        "Google cancellation independently confirmed",
    )


if __name__ == "__main__":
    try:
        audit()
    except Exception as exc:
        raise SystemExit("Audit stopped: " + type(exc).__name__) from None
