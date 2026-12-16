"""Run locally only after providing a Desktop OAuth client and a dedicated calendar."""

import logging
import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.services.calendar import SCOPES

logging.disable(logging.CRITICAL)
directory = ROOT / "secrets"
try:
    flow = InstalledAppFlow.from_client_secrets_file(directory / "google-client.json", SCOPES)
    creds = flow.run_local_server(
        host="127.0.0.1",
        port=0,
        authorization_prompt_message="",
        prompt="consent",
        timeout_seconds=180,
    )
    if not creds.refresh_token:
        raise RuntimeError
    (directory / "google-token.json").write_text(creds.to_json())
    print("Calendar authorization stored locally")
except Exception:
    raise SystemExit("Calendar consent incomplete. No credential output.") from None
