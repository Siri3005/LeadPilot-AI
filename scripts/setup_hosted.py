"""One-time interactive setup for an already provisioned Supabase login."""
import json
import logging
import os
from pathlib import Path
import re
import secrets
import tkinter as tk
from tkinter import simpledialog
from urllib.parse import quote

import psycopg
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".env"
STAGED = ROOT / ".env.pending"
STATE = ROOT / "secrets" / "setup.status"
logging.disable(logging.CRITICAL)


def mark(stage: str) -> None:
    STATE.write_text(stage, encoding="ascii")


def setup() -> None:
    mark("checking local settings")
    target = json.loads((ROOT / "secrets/setup.json").read_text())
    host, ref = target["host"], target["ref"]
    if not (re.fullmatch(r"[a-z0-9-]+\.pooler\.supabase\.com", host)
            and re.fullmatch("[a-z0-9]+", ref)):
        return
    if STAGED.exists() or dotenv_values(ENV, interpolate=False).get("DATABASE_URL"):
        mark("existing configuration requires review")
        return
    ca = (ROOT / "secrets/supabase.crt").resolve(strict=True)
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    mark("waiting for local entry")
    password = simpledialog.askstring(
        "LeadPilot-AI | Supabase setup",
        "Enter the database administrator password for LeadPilot-AI.\n"
        "Used once to set the restricted login password. It will not be saved.",
        show="*", parent=root)
    root.destroy()
    if not password:
        mark("cancelled")
        return
    mark("administrator connection")
    with psycopg.connect(host=host, port=5432, dbname="postgres", user="postgres." + ref,
                         password=password, sslmode="verify-full", sslrootcert=str(ca),
                         connect_timeout=15, autocommit=True) as db:
        del password
        mark("role safety check")
        if not db.pgconn.ssl_in_use or not db.execute("""
            SELECT current_user='postgres' AND rolcanlogin AND rolinherit AND NOT
                (rolsuper OR rolcreaterole OR rolcreatedb OR rolreplication OR rolbypassrls)
                AND pg_has_role(oid,'leadpilot_backend','USAGE')
                AND to_regclass('leadpilot.leads') IS NOT NULL
            FROM pg_roles WHERE rolname='leadpilot_app'
        """).fetchone()[0]:
            return
        app_password = secrets.token_urlsafe(48)
        uri = (f"postgresql://leadpilot_app.{ref}:{app_password}@{host}:5432/postgres"
               f"?sslmode=verify-full&sslrootcert={quote(ca.as_posix(), safe='/:')}")
        lines = ENV.read_text(encoding="utf-8-sig").splitlines()
        keep = [line for line in lines if not re.match(
            r"^\s*#?\s*(?:export\s+)?(?:DATABASE_URL|LEADPILOT_ENV)\s*=", line)]
        mark("staging restricted configuration")
        with STAGED.open("x", encoding="utf-8") as file:
            file.write("\n".join([*keep, "LEADPILOT_ENV=hosted", "DATABASE_URL=" + uri, ""]))
            file.flush()
            os.fsync(file.fileno())
        mark("setting application password")
        db.execute("SET password_encryption = 'scram-sha-256'")
        db.pgconn.change_password(b"leadpilot_app", app_password.encode())
    mark("installing local configuration")
    os.replace(STAGED, ENV)
    mark("configured")


if __name__ == "__main__":
    try:
        setup()
    except Exception:
        mark("stopped during " + STATE.read_text(encoding="ascii"))
