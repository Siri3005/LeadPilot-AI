import os
import re
from pathlib import Path

from dotenv import dotenv_values
from psycopg import Error
from psycopg.conninfo import conninfo_to_dict

ROOT = Path(__file__).resolve().parents[3]
SETTINGS = ("LEADPILOT_ENV", "LEADPILOT_API_KEY", "DATABASE_URL", "GEMINI_API_KEY", "GEMINI_MODEL", "PROMPT_VERSION", "SERVICE_CATALOG", "BUDGET_FLOORS", "OPERATOR_KEY", "OPERATOR_ID", "CALENDAR_PROVIDER", "GOOGLE_EVENT_APPROVED", "BUSINESS_TZ", "START_HOUR", "END_HOUR", "SLOT_MINUTES", "HORIZON_DAYS", "FOLLOWUP_HOURS", "LEAD_OUTREACH_LIMIT", "NURTURE_DAYS")


def load_local_config(path: Path = ROOT / ".env") -> None:
    """Load only application settings. Explicit process variables take precedence."""
    values = dotenv_values(path, interpolate=False, encoding="utf-8-sig")
    for key in SETTINGS:
        if key in values:
            os.environ.setdefault(key, values[key] or "")


def validate_database_url(url: str, environment: str) -> None:
    """Reject unsafe application DSNs without reflecting libpq errors or secrets."""
    try:
        parts = conninfo_to_dict(url)
    except (Error, ValueError):
        raise RuntimeError("Invalid database connection settings") from None

    host = parts.get("host", "")
    user = parts.get("user", "")
    if not url.startswith(("postgresql://", "postgres://")) or not user:
        raise RuntimeError("An explicit application PostgreSQL URI is required")
    if user.split(".")[0].lower() in {"postgres", "supabase_admin", "service_role"}:
        raise RuntimeError("Administrative database roles are forbidden")
    if set(parts) - {"host", "user", "password", "port", "dbname", "sslmode", "sslrootcert"}:
        raise RuntimeError("Unsupported database connection options")
    if environment == "development" and host in {"localhost", "127.0.0.1", "::1"}:
        return
    if not (
        re.fullmatch(r"[a-z0-9-]+\.pooler\.supabase\.com", host)
        and re.fullmatch(r"leadpilot_app\.[a-z0-9]+", user)
        and parts.get("password")
        and parts.get("port") == "5432"
        and parts.get("dbname") == "postgres"
        and parts.get("sslmode") == "verify-full"
        and parts.get("sslrootcert")
    ):
        raise RuntimeError("Expected a restricted Supabase session pooler URI with verified TLS")
