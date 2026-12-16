"""Opt-in hosted verification with one stable synthetic conversation."""
import logging
from pathlib import Path
import sys
from uuid import uuid4

import psycopg
from psycopg.conninfo import conninfo_to_dict
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
logging.disable(logging.CRITICAL)


def verify() -> None:
    import os
    from app.main import app
    from app.agents.extraction import Gemini
    from app.models.domain import Activity
    from app.schemas.intake import Website
    from app.schemas.qualification import Run
    from app.services.intake import ingest
    from app.workflows.qualification import qualify
    from app.repositories.postgres import PostgresRepository

    repo = app.state.repository
    target = json.loads((ROOT / "secrets/setup.json").read_text())
    parts = conninfo_to_dict(repo.dsn)
    assert parts["host"] == target["host"] and parts["user"] == "leadpilot_app." + target["ref"]
    assert os.getenv("GEMINI_API_KEY")
    with psycopg.connect(repo.dsn, connect_timeout=10) as db:
        assert db.pgconn.ssl_in_use and db.execute("""
            SELECT current_user='leadpilot_app' AND row_security_active('leadpilot.qualification_runs')
            AND has_table_privilege('leadpilot.qualification_runs','SELECT')
            AND has_table_privilege('leadpilot.qualification_runs','INSERT')
            AND has_table_privilege('leadpilot.error_queue','INSERT')
            AND NOT has_table_privilege('leadpilot.error_queue','SELECT')
            AND NOT has_table_privilege('leadpilot.qualification_runs','UPDATE,DELETE')
            AND EXISTS (SELECT 1 FROM pg_constraint WHERE conname='qualification_snapshot'
                AND conrelid='leadpilot.qualification_runs'::regclass)
        """).fetchone()[0]
    print("Restricted grants, TLS, RLS and revision uniqueness verified")
    path = ROOT / "secrets/qualification-scored.id"
    if not path.exists():
        path.write_text(uuid4().hex)
    tag = path.read_text().strip()
    event = Website(submission_id="qualification-"+tag, email=f"qa-{tag}@example.com",
                    message="I am the decision maker. I want to buy a website urgently this month. "
                            "My budget is INR 80000. Please arrange a consultation.")
    lead_id = ingest(repo, event.enquiry()).lead_id
    result = qualify(repo, lead_id, Gemini())
    other = PostgresRepository(repo.dsn)
    assert qualify(other, lead_id, Gemini()).id == result.id
    with other.transaction() as tx:
        assert len(tx.find(Run, lead_id=lead_id)) == 1
        print("Stored runs: 1. Status changes:", len(tx.find(Activity, lead_id=lead_id, action="status_changed")))
    print("Route", result.data.route, "confidence", result.confidence, "latency ms", result.data.latency_ms)
    if result.score:
        print("Score", result.score.points, result.score.grade)
    print("Attempts", result.data.attempts, "token counts", [a.get("tokens") for a in result.data.usage])
    assert result.score and result.data.route != "error"


if __name__ == "__main__":
    try:
        verify()
    except Exception as error:
        print("Verification stopped", type(error).__name__, getattr(error, "sqlstate", None))
        sys.exit(1)
