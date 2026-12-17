"""Calendar ports. Simulation never returns a Meet link."""

import os
import re
from datetime import UTC, datetime, timedelta
from typing import Protocol
from urllib.parse import quote
from zoneinfo import ZoneInfo

from app.core.config import ROOT
from app.models.actions import Appointment, Permanent, Retryable, Unknown

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events.owned",
    "https://www.googleapis.com/auth/calendar.freebusy",
]


def duration() -> timedelta:
    minutes = int(os.getenv("SLOT_MINUTES", "30"))
    if not 10 <= minutes <= 240:
        raise Permanent
    return timedelta(minutes=minutes)


class Calendar(Protocol):
    name: str

    def busy(self, start: datetime, end: datetime) -> list[tuple[datetime, datetime]]: ...
    def lookup(self, key: str) -> dict | None: ...
    def write(self, key: str, slot: datetime, operation: str) -> dict: ...


class SimulatedCalendar:
    name = "simulated"

    def __init__(self) -> None:
        self.events: dict[str, dict] = {}

    def busy(self, start, end):
        return [(v["start"], v["end"]) for v in self.events.values() if not v["cancelled"]]

    def lookup(self, key):
        return self.events.get(key)

    def write(self, key, slot, operation):
        self.events[key] = dict(
            start=slot,
            end=slot + duration(),
            cancelled=operation == "cancel",
            event_id=key,
            meet=None,
            conference="simulated",
        )
        return self.events[key]


class GoogleCalendar:
    name = "google"

    def __init__(self) -> None:
        from google.auth.transport.requests import AuthorizedSession
        from google.oauth2.credentials import Credentials

        directory = ROOT / "secrets"
        self.calendar = (directory / "calendar-id.txt").read_text().strip()
        if not re.fullmatch(r"[a-zA-Z0-9_.+-]+@group\.calendar\.google\.com", self.calendar):
            raise Permanent
        credentials = Credentials.from_authorized_user_file(directory / "google-token.json", SCOPES)
        self.session = AuthorizedSession(credentials)
        self.events = "/calendars/" + quote(self.calendar, safe="") + "/events"

    def request(self, method: str, path: str, body=None) -> dict | None:
        try:
            resp = self.session.request(
                method, "https://www.googleapis.com/calendar/v3" + path, json=body, timeout=10
            )
        except Exception:
            raise (
                Unknown
                if method in {"PATCH", "DELETE", "PUT"}
                or path.startswith("/calendars/")
                and method == "POST"
                else Retryable
            ) from None
        if resp.status_code in (404, 410) and method == "GET":
            return None
        if resp.status_code == 429:
            raise Retryable
        if resp.status_code >= 500 or resp.status_code in (408, 409):
            raise (Retryable if method == "GET" or path == "/freeBusy" else Unknown)
        if not resp.ok:
            raise Permanent
        return resp.json() if resp.content else {}

    def busy(self, start, end):
        data = self.request(
            "POST",
            "/freeBusy",
            dict(timeMin=start.isoformat(), timeMax=end.isoformat(), items=[{"id": self.calendar}]),
        )
        row = data["calendars"][self.calendar]
        if row.get("errors"):
            raise Permanent
        return [
            (datetime.fromisoformat(t["start"]), datetime.fromisoformat(t["end"]))
            for t in row["busy"]
        ]

    def lookup(self, key):
        item = self.request("GET", self.events + "/" + key)
        if not item or item.get("status") == "cancelled":
            return None
        if (
            item.get("extendedProperties", {}).get("private", {}).get("leadpilot") != key
            or item.get("id") != key
            or item.get("attendees")
        ):
            raise Permanent
        return self.parse(item)

    @staticmethod
    def parse(item):
        conference = item.get("conferenceData", {})
        link = item.get("hangoutLink")
        if not link:
            link = next(
                (
                    p.get("uri")
                    for p in conference.get("entryPoints", [])
                    if p.get("entryPointType") == "video"
                ),
                None,
            )
        if not isinstance(link, str) or not re.fullmatch(
            r"https://meet\.google\.com/[a-z]{3}-[a-z]{4}-[a-z]{3}", link
        ):
            link = None
        return dict(
            event_id=item["id"],
            start=datetime.fromisoformat(item["start"]["dateTime"]),
            end=datetime.fromisoformat(item["end"]["dateTime"]),
            cancelled=False,
            meet=link,
            conference=item.get("conferenceData", {})
            .get("createRequest", {})
            .get("status", {})
            .get("statusCode", "unavailable"),
        )

    def write(self, key, slot, operation):
        if os.getenv("GOOGLE_EVENT_APPROVED") != "yes":
            raise Permanent
        path = self.events + ("" if operation == "book" else "/" + key)
        path += "?sendUpdates=none&conferenceDataVersion=1"
        if operation == "cancel":
            self.request("DELETE", path)
            return dict(event_id=key, cancelled=True)
        data = {
            "start": {"dateTime": slot.isoformat()},
            "end": {"dateTime": (slot + duration()).isoformat()},
        }
        if operation == "move":
            return self.parse(self.request("PATCH", path, data))
        data.update(
            id=key,
            summary="LeadPilot synthetic consultation",
            extendedProperties={"private": {"leadpilot": key}},
            conferenceData={
                "createRequest": {
                    "requestId": key,
                    "conferenceSolutionKey": {"type": "hangoutsMeet"},
                }
            },
        )
        return self.parse(self.request("POST", path, data))


def configured_calendar() -> Calendar:
    provider = os.getenv("CALENDAR_PROVIDER", "simulated")
    if provider == "simulated":
        return SimulatedCalendar()
    if provider == "google":
        return GoogleCalendar()
    raise Permanent


def slots(calendar: Calendar, meetings: list[Appointment], at: datetime) -> list[datetime]:
    zone = ZoneInfo(os.getenv("BUSINESS_TZ", "Asia/Kolkata"))
    first, last = int(os.getenv("START_HOUR", "10")), int(os.getenv("END_HOUR", "18"))
    horizon = int(os.getenv("HORIZON_DAYS", "14"))
    if not (0 <= first < last <= 23 and 1 <= horizon <= 90):
        raise Permanent
    local = at.astimezone(zone)
    until = local + timedelta(days=horizon)
    busy = calendar.busy(at, until)
    busy += [
        (m.starts_at, datetime.fromisoformat(m.details["end"]))
        for m in meetings
        if m.status == "booked"
    ]
    result = []
    for i in range(horizon + 1):
        day = local + timedelta(days=i)
        if day.weekday() >= 5:
            continue
        start = day.replace(hour=first, minute=0, second=0, microsecond=0)
        close = start.replace(hour=last)
        while start + duration() <= min(close, until):
            end = start + duration()
            if start > local and not any(start < b and end > a for a, b in busy):
                result.append(start.astimezone(UTC))
                if len(result) == 3:
                    return result
            start = end
    return result
