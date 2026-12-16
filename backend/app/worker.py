"""One sweep of the durable messages inbox. Schedule externally or invoke explicitly."""

import os

from app.agents.extraction import Gemini, Provider
from app.models.domain import Lead
from app.repositories.store import Repository
from app.services.context import snapshot
from app.workflows.qualification import Stale, qualify


def sweep(repo: Repository, provider: Provider, batch: int = 20) -> int:
    processed = offset = 0
    while processed < batch:
        with repo.transaction() as tx:
            leads = tx.find(Lead, limit=50, offset=offset)
        if not leads:
            break
        offset += len(leads)
        for lead in leads:
            try:
                with repo.transaction() as tx:
                    pending = not snapshot(tx, lead.id)["cached"]
                if pending:
                    qualify(repo, lead.id, provider)
                    processed += 1
                    if processed == batch:
                        break
            except (Stale, LookupError):
                continue
    return processed


if __name__ == "__main__":
    from app.main import app

    if not os.getenv("GEMINI_API_KEY") or not os.getenv("DATABASE_URL"):
        raise SystemExit("Configure persistent storage and Gemini first")
    import sys
    import time

    from app.repositories.store import Unavailable
    from app.services.execution import poll

    while True:
        try:
            count = poll(app.state.repository, app.state.calendar, app.state.writer)
            leads = sweep(app.state.repository, Gemini())
            print("Actions processed", count, "qualifications", leads, flush=True)
        except Unavailable:
            print("Storage unavailable. Pending work retained.", flush=True)
        if "--loop" not in sys.argv:
            break
        time.sleep(15)
