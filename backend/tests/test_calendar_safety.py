"""Local-only Google adapter tests. No OAuth or calendar requests."""

from datetime import timedelta

import pytest
from app.models.actions import Permanent
from app.models.domain import now
from app.services.calendar import GoogleCalendar, configured_calendar


@pytest.mark.parametrize(
    "data",
    [
        {"id": "other", "extendedProperties": {"private": {"leadpilot": "ours"}}},
        {"id": "ours", "extendedProperties": {"private": {"leadpilot": "other"}}},
        {"id": "ours", "extendedProperties": {"private": {"leadpilot": "ours"}}, "attendees": [{}]},
    ],
)
def test_unrelated_or_shared_event_blocked(data):
    calendar = GoogleCalendar.__new__(GoogleCalendar)
    calendar.events = "/events"
    calendar.request = lambda *args: data
    with pytest.raises(Permanent):
        calendar.lookup("ours")


def test_malformed_conference_uri_not_reported():
    start = now()
    item = {
        "id": "ours",
        "start": {"dateTime": start.isoformat()},
        "end": {"dateTime": (start + timedelta(minutes=30)).isoformat()},
        "conferenceData": {
            "entryPoints": [{"entryPointType": "video", "uri": "https://example.invalid/"}]
        },
    }
    assert GoogleCalendar.parse(item)["meet"] is None


def test_missing_credentials_fail_closed(monkeypatch, tmp_path):
    monkeypatch.setenv("CALENDAR_PROVIDER", "google")
    monkeypatch.setattr("app.services.calendar.ROOT", tmp_path)
    with pytest.raises(FileNotFoundError):
        configured_calendar()
    monkeypatch.setenv("CALENDAR_PROVIDER", "simulated")
    assert configured_calendar().name == "simulated"


def test_primary_calendar_rejected(monkeypatch, tmp_path):
    directory = tmp_path / "secrets"
    directory.mkdir()
    (directory / "calendar-id.txt").write_text("primary")
    monkeypatch.setattr("app.services.calendar.ROOT", tmp_path)
    with pytest.raises(Permanent):
        GoogleCalendar()
