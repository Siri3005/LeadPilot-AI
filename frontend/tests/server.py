"""Playwright fixture, no provider credentials or external clients."""

import os
import secrets
import sys
from pathlib import Path
from uuid import uuid4

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
import json

from app.agents.extraction import MockProvider
from app.api.qualification import provider
from console import ARCHIVE, create_console, lines

os.environ.update(
    LEADPILOT_API_KEY=secrets.token_urlsafe(),
    OPERATOR_KEY=secrets.token_urlsafe(),
    OPERATOR_ID=str(uuid4()),
    GEMINI_API_KEY="fixture",
)
app = create_console(os.environ.pop("TEST_PASSPHRASE"), port=8767)
r = next(
    x
    for x in lines(ARCHIVE / "predictions.jsonl")
    if x["id"] == "H01" and x["prompt"] == "v2"
)
fixture = json.dumps(
    {
        "facts": r["fields"],
        "evidence": r["evidence"],
        "updated": [],
        "ambiguous": [],
        "conflicts": [],
        "risks": [],
    }
)
app.state.inner.dependency_overrides[provider] = lambda: MockProvider(fixture)
uvicorn.run(app, host="127.0.0.1", port=8767, access_log=False, proxy_headers=False)
