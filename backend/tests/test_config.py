import os
from secrets import token_urlsafe

import pytest

from app.core.config import SETTINGS, load_local_config, validate_database_url
from app.main import configured_repository


def test_local_settings(tmp_path, monkeypatch):
    for name in (*SETTINGS, "TEST_DATABASE_URL"):
        monkeypatch.delenv(name, raising=False)
        # Ensure additions made by the loader are undone by pytest.
        monkeypatch.setenv(name, "")
        monkeypatch.delenv(name)
    path = tmp_path / ".env"
    key = token_urlsafe(48)
    path.write_text(f"LEADPILOT_ENV=hosted\nLEADPILOT_API_KEY={key}\n"
                    "TEST_DATABASE_URL=ignored\nDATABASE_URL=\n")
    monkeypatch.setenv("LEADPILOT_ENV", "development")
    load_local_config(path)
    assert os.environ["LEADPILOT_ENV"] == "development"
    assert os.environ["LEADPILOT_API_KEY"] == key
    assert "TEST_DATABASE_URL" not in os.environ
    with pytest.raises(RuntimeError):
        configured_repository()


def test_session_pooler_validation():
    secret = token_urlsafe(32)
    uri = (f"postgresql://leadpilot_app.demo:{secret}@example.pooler.supabase.com"
           ":5432/postgres?sslmode=verify-full&sslrootcert=system")
    validate_database_url(uri, "hosted")
    for original, invalid in [("leadpilot_app", "postgres"), ("5432", "6543"),
                              ("verify-full", "require"), ("leadpilot_app", "other"),
                              ("system", "system&hostaddr=127.0.0.1"), ("5432", "invalid")]:
        with pytest.raises(RuntimeError) as failure:
            validate_database_url(uri.replace(original, invalid), "hosted")
        assert secret not in str(failure.value)


def test_no_hosted_memory_fallback(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("LEADPILOT_ENV", "hosted")
    with pytest.raises(RuntimeError):
        configured_repository()
