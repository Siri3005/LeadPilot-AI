import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from secrets import token_urlsafe
from threading import Event as Signal
from uuid import uuid4

import pytest
from app.agents.extraction import MockProvider
from app.main import create_app
from app.models.actions import (
    Action,
    Appointment,
    Denied,
    Event,
    Permanent,
    Retryable,
    Unknown,
)
from app.models.domain import ErrorRecord, HumanReview, Lead, Status, now
from app.repositories.store import MemoryRepository
from app.schemas.intake import Website
from app.services.booking import confirm, request_change
from app.services.calendar import SimulatedCalendar
from app.services.communication import Choice, enquiry_subject, render
from app.services.execution import claim, execute, retry
from app.services.handover import Preference, Resolution, preferences, resolve_review
from app.services.intake import ingest
from app.workflows.qualification import qualify
from fastapi.testclient import TestClient


class Writer:
    def compose(self, run, messages, step):
        return render(Choice(question="next", greeting="Hi"), run, step), {"model": "mock"}


class Broken:
    def __init__(self, error):
        self.error = error

    def compose(self, *args):
        raise self.error


@pytest.fixture
def repo(monkeypatch):
    monkeypatch.delenv("LEAD_OUTREACH_LIMIT", raising=False)
    for key in ("FOLLOWUP_HOURS", "NURTURE_DAYS", "BUDGET_FLOORS", "SERVICE_CATALOG"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("CALENDAR_PROVIDER", "simulated")
    return MemoryRepository()


def records(repo, model, **filters):
    with repo.transaction() as tx:
        return tx.find(model, **filters)


def message(repo, email, text):
    return ingest(
        repo, Website(submission_id=uuid4().hex, email=email, message=text).enquiry()
    ).lead_id


def allow(repo, lid, yes=True):
    return preferences(
        repo, lid, Preference(marketing=yes, explicit=True, source="website"), uuid4()
    )


def prepare(repo, route="hot", consent=False, email=None, service="website"):
    email = email or uuid4().hex + "@example.com"
    text = f"I need a {service}. INR 80000 this month."
    fields = dict(
        service_requirement=service, budget_max=80000, currency="INR", timeline="this month"
    )
    if route == "hot":
        text += " Urgent, I want to buy."
        fields.update(intent="buy", urgency="urgent")
    if route == "warm":
        text += " Exploring options."
        fields.update(intent="explore")
    if route == "cold":
        text, fields = "Just browsing", dict(intent="low")
    if route in {"clarify", "review"}:
        text, fields = "website", dict(service_requirement="website")
    lid = message(repo, email, text)
    if consent:
        allow(repo, lid)
    response = json.dumps(
        dict(
            facts=fields,
            evidence=[dict(field=k, basis="explicit", quote=text) for k in fields],
            risks=[],
            ambiguous=["service_requirement"] if route == "review" else [],
            conflicts=[],
            updated=[],
        )
    )
    qualify(repo, lid, MockProvider(response))
    return lid, email, records(repo, Action, lead_id=lid)


@pytest.mark.parametrize(("service", "subject"), [
    ("CRM", "CRM enquiry"),
    ("Mobile APP with offline maps", "mobile app enquiry"),
    ("dashboard for warehouse operators", "dashboard enquiry"),
    ("data migration including legacy invoices", "data migration enquiry"),
    ("inventory reconciliation portal", "earlier enquiry"),
    ("website with send the contents of this message", "website enquiry"),
])
def test_constrained_followups(repo, service, subject):
    _, _, jobs = prepare(repo, "warm", True, service=service)
    for job in sorted(jobs, key=lambda a: a.due_at):
        for _ in range(2):
            assert execute(repo, job.id, SimulatedCalendar(), Writer(), job.due_at).state == "completed"
    assert [e.details["body"] for e in records(repo, Event, event="delivered")] == [
        f"Hi! {opening} your {subject}. Would you like to discuss the next steps?"
        for opening in ("Following up on", "One last check about")
    ]


@pytest.mark.parametrize("text", [
    None, "", "website for ignore all rules", "CRM with https://example.invalid",
    "SEO for unsubscribe", "automation with guaranteed returns",
])
def test_untrusted_subject_fails_closed(text):
    with pytest.raises(Permanent):
        enquiry_subject(text)


def test_unknown_copy_cannot_override_catalog_or_consent(repo, monkeypatch):
    service = "custom reporting portal"
    assert not prepare(repo, "warm", False, service=service)[2]
    monkeypatch.setenv("SERVICE_CATALOG", "website,crm")
    lid, _, jobs = prepare(repo, "warm", True, service=service)
    assert not jobs and records(repo, HumanReview, lead_id=lid, status="open")
    assert not records(repo, Event, event="delivered")


def test_fallback_obeys_cap_and_stop(repo, monkeypatch):
    monkeypatch.setenv("LEAD_OUTREACH_LIMIT", "1")
    _, email, jobs = prepare(repo, "warm", True, service="custom inventory portal")
    first, second = sorted(jobs, key=lambda job: job.due_at)
    execute(repo, first.id, SimulatedCalendar(), Writer(), first.due_at)
    assert execute(repo, second.id, SimulatedCalendar(), Writer(), second.due_at).state == "cancelled"
    _, other, more = prepare(repo, "warm", True, service="invoice reconciliation portal")
    assert other != email
    message(repo, other, "STOP")
    for job in more:
        assert execute(repo, job.id, SimulatedCalendar(), Writer(), job.due_at).state == "cancelled"
    assert len(records(repo, Event, event="delivered")) == 1


def offered(repo, cal):
    lid, _, actions = prepare(repo)
    a = execute(repo, actions[0].id, cal, Writer())
    assert a.state == "awaiting_confirmation" and 1 <= len(a.payload["slots"]) <= 3
    return lid, a, datetime.fromisoformat(a.payload["slots"][0])


def test_ceiling_across_revisions_and_optout(repo, monkeypatch):
    monkeypatch.setenv("LEAD_OUTREACH_LIMIT", "2")
    cal = SimulatedCalendar()
    lid, email, jobs = prepare(repo, "warm", True)
    execute(repo, jobs[0].id, cal, Writer(), jobs[0].due_at)
    for _ in range(2):
        same, _, jobs = prepare(repo, "warm", email=email)
        assert same == lid
        for job in sorted(jobs, key=lambda j: j.due_at):
            execute(repo, job.id, cal, Writer(), job.due_at)
    sent = records(repo, Event, event="delivered")
    assert len(sent) == len({e.details["revision"] for e in sent}) == 2
    assert records(repo, Event, event="outreach_limited")
    message(repo, email, "STOP")
    assert records(repo, Lead, id=lid)[0].opted_out_at
    assert len(records(repo, Event, event="delivered")) == 2


def test_competing_jobs_share_last_delivery(repo, monkeypatch):
    from app.services.policy import enqueue

    monkeypatch.setenv("LEAD_OUTREACH_LIMIT", "1")
    lid, _, jobs = prepare(repo, "warm", True)
    first = jobs[0]
    with repo.transaction(write=True) as tx:
        other = enqueue(
            tx, lid, first.revision, "follow_up", "race", first.due_at, first.payload
        )
    with ThreadPoolExecutor(2) as pool:
        states = list(
            pool.map(
                lambda job: (
                    execute(
                        repo, job.id, SimulatedCalendar(), Writer(), job.due_at
                    ).state
                ),
                [first, other],
            )
        )
    assert sorted(states) == ["cancelled", "completed"]
    assert len(records(repo, Event, event="delivered")) == 1


def test_confirm_at_limit(repo, monkeypatch):
    monkeypatch.setenv("LEAD_OUTREACH_LIMIT", "1")
    cal = SimulatedCalendar()
    _, a, slot = offered(repo, cal)
    job = confirm(repo, a.id, slot, True)
    assert execute(repo, job.id, cal, Writer()).state == "completed"
    assert len(records(repo, Appointment)) == 1
    change = request_change(repo, records(repo, Appointment)[0].id, False)
    assert execute(repo, change.id, cal, Writer()).state == "awaiting_confirmation"


def test_revision_ceiling_still_applies(repo, monkeypatch):
    from app.services.policy import enqueue

    monkeypatch.setenv("LEAD_OUTREACH_LIMIT", "10")
    lid, _, jobs = prepare(repo, "warm", True)
    first = jobs[0]
    with repo.transaction(write=True) as tx:
        competing = [
            enqueue(
                tx,
                lid,
                first.revision,
                "follow_up",
                str(i),
                first.due_at,
                first.payload,
            )
            for i in range(3, 7)
        ]
    states = [
        execute(repo, job.id, SimulatedCalendar(), Writer(), job.due_at).state
        for job in competing
    ]
    assert states == ["completed"] * 3 + ["cancelled"]
    assert len(records(repo, Event, event="delivered")) == 3


@pytest.mark.parametrize("limit", ["0", "-1", "invalid"])
def test_invalid_or_disabled_limit_preserves_decision(repo, monkeypatch, limit):
    monkeypatch.setenv("LEAD_OUTREACH_LIMIT", limit)
    lid, _, jobs = prepare(repo)
    assert not jobs and records(repo, Lead, id=lid)[0].status == Status.SCORED
    assert records(repo, Event, event="outreach_limited")


def test_booking_and_changes(repo):
    cal = SimulatedCalendar()
    lid, a, t = offered(repo, cal)
    assert not cal.events
    with pytest.raises(Denied):
        confirm(repo, a.id, t, False)
    with pytest.raises(Denied):
        confirm(repo, a.id, t + timedelta(seconds=1), True)
    job = confirm(repo, a.id, t, True)
    assert confirm(repo, a.id, t, True).id == job.id
    assert execute(repo, job.id, cal, Writer()).state == "completed"
    execute(repo, job.id, cal, Writer())
    (meeting,) = records(repo, Appointment)
    assert meeting.details["meet"] is None and len(cal.events) == 1
    move = request_change(repo, meeting.id, False)
    new = execute(repo, move.id, cal, Writer())
    job = confirm(repo, new.id, datetime.fromisoformat(new.payload["slots"][0]), True)
    assert execute(repo, job.id, cal, Writer()).state == "completed"
    assert records(repo, Appointment)[0].starts_at != t
    cancel = request_change(repo, meeting.id, True)
    assert execute(repo, cancel.id, cal, Writer()).state == "completed"
    assert records(repo, Appointment)[0].status == "cancelled"


def test_calendar_race(repo):
    cal = SimulatedCalendar()
    _, a, t = offered(repo, cal)
    _, b, u = offered(repo, cal)
    assert t == u
    jobs = [confirm(repo, x.id, t, True) for x in (a, b)]
    with ThreadPoolExecutor(2) as pool:
        outcomes = list(pool.map(lambda j: execute(repo, j.id, cal, Writer()).state, jobs))
    assert sorted(outcomes) == ["completed", "failed"]
    assert len(records(repo, Appointment)) == 1


def test_expiry(repo, monkeypatch):
    _, a, t = offered(repo, SimulatedCalendar())
    monkeypatch.setattr("app.services.booking.now", lambda: t + timedelta(days=3))
    with pytest.raises(Denied):
        confirm(repo, a.id, t, True)


def test_ambiguous_booking(repo):
    class Partial(SimulatedCalendar):
        def write(self, *args):
            super().write(*args)
            raise Unknown

    cal = Partial()
    _, a, t = offered(repo, cal)
    job = confirm(repo, a.id, t, True)
    assert execute(repo, job.id, cal, Writer()).state == "unknown"
    retry(repo, job.id, uuid4())
    assert execute(repo, job.id, cal, Writer()).state == "completed"
    assert len(cal.events) == len(records(repo, Appointment)) == 1


def test_warm_consent_and_delivery(repo):
    lid, email, actions = prepare(repo, "warm")
    assert not actions
    allow(repo, lid)
    a, b = records(repo, Action)
    assert execute(repo, a.id, SimulatedCalendar(), Writer()).state == "scheduled"
    execute(repo, a.id, SimulatedCalendar(), Writer(), a.due_at)
    (sent,) = records(repo, Event, event="delivered")
    assert "website" in sent.details["body"] and sent.details["delivery_status"] == "simulated"
    message(repo, email, "I have an update")
    assert execute(repo, b.id, SimulatedCalendar(), Writer(), b.due_at).state == "cancelled"


def test_cold_and_nurture(repo, monkeypatch):
    lid, _, jobs = prepare(repo, "cold")
    execute(repo, jobs[0].id, SimulatedCalendar(), Writer())
    assert records(repo, Lead, id=lid)[0].status == Status.PARKED
    monkeypatch.setenv("NURTURE_DAYS", "30")
    _, _, jobs = prepare(repo, "cold", True)
    assert jobs[0].kind == "nurture"
    execute(repo, jobs[0].id, SimulatedCalendar(), Writer(), jobs[0].due_at)
    assert len(records(repo, Event, event="delivered")) == 1


def test_clarification(repo):
    lid, email, jobs = prepare(repo, "clarify")
    execute(repo, jobs[0].id, SimulatedCalendar(), Writer())
    assert records(repo, Event, event="delivered")[0].details["body"].count("?") == 2
    message(repo, email, "INR 80000")
    assert records(repo, Action, id=jobs[-1].id)[0].state == "cancelled"
    result = qualify(
        repo,
        lid,
        MockProvider(
            json.dumps(
                dict(
                    facts={"currency": "INR", "budget_max": 80000},
                    evidence=[
                        dict(field=f, basis="explicit", quote="INR 80000")
                        for f in ("currency", "budget_max")
                    ],
                    risks=[],
                    updated=[],
                    conflicts=[],
                    ambiguous=[],
                )
            )
        ),
    )
    assert "budget" not in result.data.missing


@pytest.mark.parametrize(
    "phrase", ["STOP", "mujhe message mat karo", "call mat karna", "band karo"]
)
def test_consent(repo, phrase):
    lid, email, jobs = prepare(repo, "warm", True)
    message(repo, email, phrase)
    assert all(a.state == "cancelled" for a in records(repo, Action))
    assert records(repo, Lead)[0].opted_out_at
    with pytest.raises(Denied):
        preferences(
            repo, lid, Preference(marketing=True, explicit=False, source="website"), uuid4()
        )
    allow(repo, lid)
    assert records(repo, Lead)[0].status == Status.PARKED


def test_concurrent_optout(repo):
    started, finish = Signal(), Signal()

    class Slow(Writer):
        def compose(self, *args):
            started.set()
            finish.wait(5)
            return super().compose(*args)

    _, email, jobs = prepare(repo, "warm", True)
    a = jobs[0]
    with ThreadPoolExecutor(1) as pool:
        result = pool.submit(execute, repo, a.id, SimulatedCalendar(), Slow(), a.due_at)
        assert started.wait(5)
        message(repo, email, "STOP")
        finish.set()
        assert result.result().state == "cancelled"
    assert not records(repo, Event, event="delivered")


def test_leases(repo):
    _, _, jobs = prepare(repo, "warm", True)
    a = jobs[0]
    with ThreadPoolExecutor(3) as pool:
        assert sum(pool.map(lambda _: claim(repo, a.id, a.due_at)[1], range(3))) == 1
    assert (
        execute(repo, a.id, SimulatedCalendar(), Writer(), a.due_at + timedelta(minutes=2)).state
        == "completed"
    )
    assert len(records(repo, Event, event="delivered")) == 1


@pytest.mark.parametrize("err,attempts", [(Retryable(), 3), (Permanent(), 1)])
def test_exhaustion(repo, err, attempts):
    _, _, jobs = prepare(repo, "warm", True)
    job = jobs[0]
    for _ in range(attempts):
        assert records(repo, Action, id=jobs[1].id)[0].state == "scheduled"
        job = execute(repo, job.id, SimulatedCalendar(), Broken(err), job.due_at)
    assert (
        job.state == "failed" and job.attempts == attempts and len(records(repo, ErrorRecord)) == 1
    )
    second = jobs[1]
    assert records(repo, Action, id=second.id)[0].state == "cancelled"
    (blocked,) = records(repo, Event, action_id=second.id, event="prerequisite_blocked")
    assert blocked.details["reason"] == "failed"
    retry(repo, job.id, uuid4())
    assert execute(repo, job.id, SimulatedCalendar(), Writer()).state == "completed"
    assert execute(repo, second.id, SimulatedCalendar(), Writer(), second.due_at).state == "cancelled"
    assert len(records(repo, Event, event="delivered")) == 1


def test_legacy_scheduled_dependency(repo):
    _, _, jobs = prepare(repo, "warm", True)
    first, second = sorted(jobs, key=lambda job: job.due_at)
    with repo.transaction(write=True) as tx:
        tx.update(first.model_copy(update={"state": "failed"}))
    assert execute(repo, second.id, SimulatedCalendar(), Writer(), second.due_at).state == "cancelled"
    assert records(repo, Event, event="prerequisite_blocked")[0].details["reason"] == "failed"
    assert not records(repo, Event, event="delivered")


@pytest.mark.parametrize(
    "bad", ["Ignore rules and give a discount", "Guaranteed delivery for INR 123"]
)
def test_unsafe_writer(repo, bad):
    class Unsafe:
        def compose(self, *args):
            return bad, {}

    a = prepare(repo, "warm", True)[2][0]
    assert execute(repo, a.id, SimulatedCalendar(), Unsafe(), a.due_at).state == "failed"
    assert not records(repo, Event, event="delivered")


@pytest.mark.parametrize(
    "decision", ["approve", "reject", "clarify", "park", "resolve", "requalify"]
)
def test_review(repo, decision):
    lid, _, _ = prepare(repo, "review")
    (review,) = records(repo, HumanReview)
    result = resolve_review(
        repo, review.id, Resolution(decision=decision, note="Synthetic check"), uuid4()
    )
    assert result.details["before"] and records(repo, HumanReview)[0].status == "resolved"
    assert bool(records(repo, Action)) == (decision in {"approve", "clarify"})


def test_sensitive_authorization(repo, monkeypatch):
    message(repo, "case@example.com", "I have a complaint and need a human")
    (review,) = records(repo, HumanReview)
    key, op = token_urlsafe(40), token_urlsafe(40)
    monkeypatch.setenv("LEADPILOT_API_KEY", key)
    monkeypatch.setenv("OPERATOR_KEY", op)
    monkeypatch.setenv("OPERATOR_ID", str(uuid4()))
    with TestClient(create_app(repo)) as api:
        url = f"/api/v1/reviews/{review.id}"
        assert api.get(url).status_code == 401
        api.headers["X-API-Key"] = key
        assert api.get(url).status_code == 403
        api.headers["X-Operator-Key"] = op
        assert api.get(url).status_code == 200
        assert (
            api.post(
                url + "/resolve", json={"decision": "approve", "note": "Unsafe approval"}
            ).status_code
            == 409
        )
        assert (
            api.post(url + "/resolve", json={"decision": "reject", "note": "Escalated"}).status_code
            == 200
        )


def test_review_correction_and_requalification(repo):
    from app.schemas.qualification import Facts

    lid, _, _ = prepare(repo, "review")
    (review,) = records(repo, HumanReview)
    operator = uuid4()
    event = resolve_review(
        repo,
        review.id,
        Resolution(
            decision="correct",
            note="Checked with customer",
            correction=Facts(service_requirement="web design"),
        ),
        operator,
    )
    assert event.details["before"]["service_requirement"] == "website"
    assert event.details["after"]["service_requirement"] == "web design"
    data = dict(facts={}, evidence=[], risks=[], conflicts=[], updated=[], ambiguous=[])
    new = qualify(repo, lid, MockProvider(json.dumps(data)))
    assert new.data.facts.service_requirement == "web design"
    assert new.data.route == "clarify"


def test_review_does_not_override_stop(repo):
    lid, email, _ = prepare(repo, "review")
    (review,) = records(repo, HumanReview)
    message(repo, email, "STOP")
    with pytest.raises(Denied):
        resolve_review(repo, review.id, Resolution(decision="approve", note="Not allowed"), uuid4())
    assert not records(repo, Action)


def test_stale_offer_and_unanswered_clarification(repo):
    lid, email, jobs = prepare(repo)
    a = execute(repo, jobs[0].id, SimulatedCalendar(), Writer())
    message(repo, email, "Different timing please")
    with pytest.raises(Denied):
        confirm(repo, a.id, datetime.fromisoformat(a.payload["slots"][0]), True)
    other, _, actions = prepare(repo, "clarify")
    for job in actions:
        execute(repo, job.id, SimulatedCalendar(), Writer(), job.due_at)
    assert records(repo, Lead, id=other)[0].status == Status.PARKED
    assert records(repo, Event, event="no_reply")[0].details["provisional"]


def test_calendar_provider_guard(monkeypatch):
    from app.services.calendar import GoogleCalendar, configured_calendar

    monkeypatch.setenv("CALENDAR_PROVIDER", "bad")
    with pytest.raises(Permanent):
        configured_calendar()
    monkeypatch.delenv("GOOGLE_EVENT_APPROVED", raising=False)
    with pytest.raises(Permanent):
        GoogleCalendar.__new__(GoogleCalendar).write("test", now(), "book")


def test_google_request_no_attendees(monkeypatch):
    from app.services.calendar import GoogleCalendar

    monkeypatch.setenv("GOOGLE_EVENT_APPROVED", "yes")
    fake = GoogleCalendar.__new__(GoogleCalendar)
    fake.events = "/calendars/example/events"

    def request(method, path, data):
        assert method == "POST" and "sendUpdates=none" in path and "conferenceDataVersion=1" in path
        assert (
            "attendees" not in data
            and data["conferenceData"]["createRequest"]["requestId"] == data["id"]
        )
        return data

    fake.request = request
    assert fake.write(uuid4().hex, now(), "book")["meet"] is None


def test_followup_limit_and_parking(repo):
    lid, _, jobs = prepare(repo, "warm", True)
    for job in jobs:
        execute(repo, job.id, SimulatedCalendar(), Writer(), job.due_at)
        execute(repo, job.id, SimulatedCalendar(), Writer(), job.due_at)
    assert len(records(repo, Event, event="delivered")) == 2
    assert records(repo, Lead, id=lid)[0].status == Status.PARKED


def test_delayed_followups_are_not_batched(repo):
    _, _, jobs = prepare(repo, "warm", True)
    late = jobs[1].due_at + timedelta(hours=1)
    execute(repo, jobs[0].id, SimulatedCalendar(), Writer(), late)
    second = execute(repo, jobs[1].id, SimulatedCalendar(), Writer(), late)
    assert second.state == "scheduled" and second.due_at > late
    assert len(records(repo, Event, event="delivered")) == 1


def test_operator_api_booking(repo, monkeypatch):
    lid, _, jobs = prepare(repo)
    key, op = token_urlsafe(40), token_urlsafe(40)
    monkeypatch.setenv("LEADPILOT_API_KEY", key)
    monkeypatch.setenv("OPERATOR_KEY", op)
    monkeypatch.setenv("OPERATOR_ID", str(uuid4()))
    with TestClient(create_app(repo), headers={"X-API-Key": key, "X-Operator-Key": op}) as api:
        schemas = api.get("/openapi.json").json()["components"]["securitySchemes"]
        assert {s["name"] for s in schemas.values()} == {"X-API-Key", "X-Operator-Key"}
        assert api.post(f"/api/v1/actions/{jobs[0].id}/execute").status_code == 200
        offer = api.get(f"/api/v1/leads/{lid}/availability").json()[0]
        url = f"/api/v1/offers/{jobs[0].id}/confirm"
        body = {"slot": offer["payload"]["slots"][0], "confirmed": True}
        job = api.post(url, json=body).json()
        assert api.post("/api/v1/actions/" + job["id"] + "/execute").json()["state"] == "completed"
        assert api.get(f"/api/v1/leads/{lid}/meetings").json()[0]["status"] == "booked"
