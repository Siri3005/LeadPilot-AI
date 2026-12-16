"""Two separate worker processes recover a single synthetic clarification job."""

import json
import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path
from uuid import UUID, uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.agents.extraction import MockProvider
from app.core.config import load_local_config, validate_database_url
from app.models.actions import Action, Event
from app.repositories.postgres import PostgresRepository
from app.schemas.intake import Website
from app.services.calendar import SimulatedCalendar
from app.services.communication import GeminiWriter
from app.services.execution import claim, execute
from app.services.intake import ingest
from app.workflows.qualification import qualify
from psycopg.conninfo import conninfo_to_dict


def run() -> None:
    load_local_config()
    dsn = os.environ["DATABASE_URL"]
    validate_database_url(dsn, "hosted")
    target = json.loads((ROOT / "secrets/setup.json").read_text())
    opts = conninfo_to_dict(dsn)
    assert opts["host"] == target["host"] and opts["user"] == "leadpilot_app." + target["ref"]
    repo = PostgresRepository(dsn)
    path = ROOT / "secrets/restart.id"
    if len(sys.argv) == 1:
        for step in ("claim", "recover"):
            subprocess.run([sys.executable, __file__, step], check=True, timeout=180)
        return
    if sys.argv[1] == "claim" and not path.exists():
        event = Website(submission_id=uuid4().hex, message="website")
        lid = ingest(repo, event.enquiry()).lead_id
        data = dict(
            facts={"service_requirement": "website"},
            evidence=[dict(field="service_requirement", quote="website", basis="explicit")],
            ambiguous=[],
            conflicts=[],
            updated=[],
            risks=[],
        )
        qualify(repo, lid, MockProvider(json.dumps(data)))
        with repo.transaction() as tx:
            (job,) = tx.find(Action, lead_id=lid, kind="clarify")
        assert claim(repo, job.id, job.due_at)[1]
        path.write_text(str(job.id))
        print("First worker exited after claim")
    if sys.argv[1] == "recover":
        with repo.transaction() as tx:
            (job,) = tx.find(Action, id=UUID(path.read_text()))
        assert job.kind == "clarify"
        if job.state != "completed":
            execute(
                repo,
                job.id,
                SimulatedCalendar(),
                GeminiWriter(),
                job.lease_until + timedelta(seconds=1),
            )
        with repo.transaction() as tx:
            assert len(tx.find(Event, action_id=job.id, event="delivered")) == 1
            assert tx.find(Action, id=job.id)[0].state == "completed"
        print("PASS separate worker readback after lease expiry, one simulated clarification")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print("Restart verification incomplete", type(exc).__name__)
        sys.exit(1)
