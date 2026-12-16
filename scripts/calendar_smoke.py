"""Manually approved one-event smoke. Never creates attendees or sends third-party invitations."""

import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from time import sleep
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
logging.disable(logging.CRITICAL)
from app.core.config import load_local_config
from app.models.domain import now
from app.services.calendar import GoogleCalendar, duration, slots


def smoke() -> None:
    load_local_config()
    if os.getenv("GOOGLE_EVENT_APPROVED") != "yes" or "--approved-test-event" not in sys.argv:
        raise SystemExit("Real test event disabled pending explicit approval.")
    calendar = GoogleCalendar()
    path = ROOT / "secrets/google-smoke.id"
    if not path.exists():
        options = slots(calendar, [], now())
        if not options:
            raise SystemExit("No provider availability")
        print("First available test slot", options[0].isoformat())
        if input("Confirm this dedicated-calendar test time by typing CONFIRM: ") != "CONFIRM":
            return
        path.write_text(uuid4().hex + " " + options[0].isoformat())
        fresh = True
    else:
        fresh = False
    key, date = path.read_text().split()
    slot = datetime.fromisoformat(date)
    item = calendar.lookup(key)
    if not item:
        if not fresh or slot <= now() or calendar.busy(slot, slot + duration()):
            raise SystemExit("Check the test calendar manually before any new attempt.")
        item = calendar.write(key, slot, "book")
    for _ in range(5):
        if item and item.get("meet"):
            print("Real event and Meet link confirmed. No attendees invited.")
            return
        sleep(2)
        item = calendar.lookup(key)
    raise SystemExit("Meet creation unverified. Inspect the test event.")


if __name__ == "__main__":
    try:
        smoke()
    except Exception:
        raise SystemExit("Calendar verification incomplete. No automatic replay.") from None
