import json

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from secrets import token_hex
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import configured_repository, create_app
from app.models.domain import Activity, HumanReview, Identity, Lead, Message, Status, WebhookEvent
from app.repositories.postgres import PostgresRepository
from app.repositories.store import MemoryRepository, MemorySession, Unavailable
from app.schemas.intake import Website
from app.services.intake import ingest
from app.services.status import automation_allowed, transition

BASE = "/api/v1"


def fixture(name):
    return json.loads((Path(__file__).parent / "fixtures" / f"{name}.json").read_text())


@pytest.fixture
def client(monkeypatch):
    key = token_hex(32)
    monkeypatch.setenv("LEADPILOT_API_KEY", key)
    with TestClient(create_app(MemoryRepository()), headers={"X-API-Key": key}) as api:
        yield api


def post(client, sample, **updates):
    data = fixture(sample) | updates
    channel = "instagram" if "message_id" in data else "website"
    return client.post(f"{BASE}/webhooks/{channel}", json=data)


def test_auth_and_not_found(client):
    client.headers.clear()
    assert post(client, "instagram").status_code == 401
    assert client.get(BASE + "/leads").status_code == 401


def test_missing_lead(client):
    for suffix in ("", "/activities"):
        assert client.get(f"{BASE}/leads/{uuid4()}{suffix}").status_code == 404


def test_normalization_and_history(client):
    first = post(client, "instagram", sender_id=" demo-42 ")
    assert first.status_code == 201
    result = first.json()
    second = post(client, "second_channel")
    assert second.status_code == 201
    assert second.json()["lead_id"] == result["lead_id"]
    assert len(client.get(BASE + "/leads").json()) == 1
    url = BASE + "/leads/" + result["lead_id"]
    data = client.get(url).json()
    assert data["contact"] == {"name": "Demo One", "email": "one@example.com", "phone": None}
    a, b = data["messages"]
    assert (a["source"], b["source"]) == ("instagram", "website")
    assert a["sent_at"] == "2026-12-16T05:30:00Z"
    assert a["content"] == fixture("instagram")["text"]
    assert a["external_id"] == "demo-42"
    assert b["sent_at"] is None
    logs = client.get(url + "/activities").json()
    assert len(logs) == 2
    assert logs[0]["correlation_id"] == result["correlation_id"]
    assert logs[0]["webhook_id"] == a["webhook_id"]
    assert logs[1]["outcome"] == "linked"


@pytest.mark.parametrize("changes", [
    {}, {"email": None, "message": " "}, {"email": None, "phone": "123"},
    {"email": None, "submitted_at": "2026-01-01T00:00:00"}, {"opt_out": "false"},
])
def test_invalid(client, changes):
    response = post(client, "invalid", **changes)
    assert response.status_code == 422
    assert "input" not in response.text
    assert client.get(BASE + "/leads").json() == []


def test_phones_and_missing(client):
    assert post(client, "website").status_code == 201
    post(client, "international")
    for event in ("a", "b"):
        post(client, "missing", submission_id=event, name="Demo Two")
    rows = client.get(BASE + "/leads").json()
    assert [row["contact"]["phone"] for row in rows] == ["+919876543210", "+12025550123", None, None]
    assert post(client, "instagram", email=None, phone="+919876543210").json()["lead_id"] == rows[0]["id"]
    assert post(client, "hinglish", email=None).json()["lead_id"] == rows[0]["id"]


def test_duplicate_and_collision(client):
    first = post(client, "instagram").json()
    replay = post(client, "repeat")
    assert replay.status_code == 200 and replay.json() == first | {"duplicate": True}
    assert post(client, "repeat", text="different").status_code == 409
    assert post(client, "website", submission_id=first["event_id"]).status_code == 201
    with client.app.state.repository.transaction() as tx:
        for model in (Message, Activity, WebhookEvent, Lead):
            assert len(tx.find(model)) == 2


def test_conflict(client):
    ids = {post(client, name).json()["lead_id"] for name in ("instagram", "website")}
    result = post(client, "conflict").json()
    assert result["outcome"] == "review" and result["lead_id"] not in ids
    with client.app.state.repository.transaction() as tx:
        review, = tx.find(HumanReview)
        assert set(map(str, review.candidates)) == ids
        assert not tx.find(Identity, lead_id=review.lead_id)
        assert tx.find(Lead, id=review.lead_id)[0].status == Status.HUMAN_REVIEW
        assert len(tx.find(Message)) == 3


def test_status_and_optout(client):
    repo = client.app.state.repository
    lead_id = UUID(post(client, "instagram").json()["lead_id"])
    with pytest.raises(ValueError):
        transition(repo, lead_id, Status.MEETING_BOOKED)
    assert automation_allowed(transition(repo, lead_id, Status.QUALIFYING))
    post(client, "opt_out", opt_out=False)
    post(client, "hinglish")
    with pytest.raises(ValueError):
        transition(repo, lead_id, Status.QUALIFYING)
    with repo.transaction() as tx:
        lead, = tx.find(Lead)
        assert lead.opted_out_at and not automation_allowed(lead)
        logs = tx.find(Activity, action="status_changed")
        assert [(r.previous_status, r.new_status) for r in logs] == [
            ("NEW", "QUALIFYING"), ("QUALIFYING", "OPTED_OUT")]


def test_failure_and_retry(client, monkeypatch):
    original = MemorySession.add

    def fail(self, record):
        original(self, record)
        if isinstance(record, Message):
            raise Unavailable("sensitive")

    with monkeypatch.context() as patch:
        patch.setattr(MemorySession, "add", fail)
        response = post(client, "website")
        assert response.status_code == 503 and "sensitive" not in response.text
    assert not client.app.state.repository.rows
    assert post(client, "website").status_code == 201


def test_config(monkeypatch):
    monkeypatch.setenv("LEADPILOT_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", "postgresql://phase2_test@localhost/test")
    assert isinstance(configured_repository(), PostgresRepository)
    monkeypatch.delenv("DATABASE_URL")
    monkeypatch.setenv("LEADPILOT_ENV", "production")
    with pytest.raises(RuntimeError):
        configured_repository()


def test_concurrent():
    repo = MemoryRepository()
    event = Website(**fixture("website")).enquiry()
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda _: ingest(repo, event), range(20)))
    assert sum(not r.duplicate for r in results) == 1
    with repo.transaction() as tx:
        assert len(tx.find(Message)) == 1
