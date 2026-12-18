"""Keyless, single-worker Render entry point. Never read local configuration."""

import os
import secrets
from pathlib import Path
from uuid import uuid4

import uvicorn
from fastapi import FastAPI

from console import create_console


def build_demo(secret: Path = Path("/etc/secrets/demo-passphrase")) -> FastAPI:
    if any(os.getenv(key) for key in ("DATABASE_URL", "GEMINI_API_KEY", "GOOGLE_API_KEY")):
        raise RuntimeError("Remove provider credentials from the demo")
    password = secret.read_text(encoding="utf8").strip()
    if len(password) < 32:
        raise RuntimeError("A strong demo passphrase is required")
    os.environ.update(
        LEADPILOT_API_KEY=secrets.token_urlsafe(40),
        OPERATOR_KEY=secrets.token_urlsafe(40),
        OPERATOR_ID=str(uuid4()),
        CALENDAR_PROVIDER="simulated",
        GOOGLE_EVENT_APPROVED="no",
        LANGSMITH_TRACING="false",
        LANGCHAIN_TRACING_V2="false",
    )
    return create_console(password, public_host=os.environ["RENDER_EXTERNAL_HOSTNAME"])


if __name__ == "__main__":
    uvicorn.run(
        build_demo(), host="0.0.0.0", port=int(os.getenv("PORT", "10000")),
        access_log=False, proxy_headers=False,
    )
