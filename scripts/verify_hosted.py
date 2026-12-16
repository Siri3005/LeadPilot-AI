"""Non-destructive hosted smoke test. Reuses the local run ID across retries."""
from contextlib import contextmanager
import json
import logging
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from uuid import uuid4

import httpx
import psycopg
from psycopg.conninfo import conninfo_to_dict
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.core.config import SETTINGS, validate_database_url

logging.disable(logging.CRITICAL)
ACTIVE = {"leads", "lead_identities", "messages", "activity_logs", "webhook_events", "human_reviews", "follow_ups", "meetings", "action_events"}
ALL = ACTIVE | {"qualification_runs", "follow_ups", "meetings", "error_queue"}


def check(ok: bool, label: str) -> None:
    if not ok:
        raise RuntimeError
    print("PASS", label, flush=True)


def catalog(db: psycopg.Connection) -> None:
    check(db.pgconn.ssl_in_use, "restricted connection with verified TLS")
    check(db.execute("""
        SELECT current_user='leadpilot_app' AND rolinherit AND rolcanlogin
          AND NOT (rolsuper OR rolcreaterole OR rolcreatedb OR rolreplication OR rolbypassrls)
          AND pg_has_role(oid,'leadpilot_backend','USAGE')
          AND has_schema_privilege('leadpilot','USAGE')
          AND NOT has_schema_privilege('leadpilot','CREATE')
        FROM pg_roles WHERE rolname=current_user
    """).fetchone()[0], "restricted login and inherited schema access")
    check_tables(db)


def check_tables(db: psycopg.Connection) -> None:
    rows = db.execute("""
        SELECT c.relname, c.relrowsecurity AND row_security_active(c.oid),
          (SELECT count(*)=1 AND bool_and(polname='backend_only' AND polcmd='*'
           AND polroles=ARRAY['leadpilot_backend'::regrole::oid]
           AND pg_get_expr(polqual,polrelid)='true' AND pg_get_expr(polwithcheck,polrelid)='true')
           FROM pg_policy WHERE polrelid=c.oid),
          has_table_privilege(c.oid,'SELECT'), has_table_privilege(c.oid,'INSERT'),
          has_table_privilege(c.oid,'DELETE,TRUNCATE,UPDATE,REFERENCES,TRIGGER'),
          ARRAY(SELECT attname FROM pg_attribute WHERE attrelid=c.oid AND attnum>0
                AND NOT attisdropped AND has_column_privilege(c.oid,attnum,'UPDATE'))
        FROM pg_class c WHERE relnamespace='leadpilot'::regnamespace AND relkind='r'
    """).fetchall()
    check({r[0] for r in rows} == ALL, "all eleven tables")
    for name, rls, policy, read, insert, elevated, columns in rows:
        expected = {
            "leads": {"contact","status","opted_out_at","updated_at"},
            "meetings": {"starts_at","status","details"},
            "follow_ups": {"status","state","due_at","attempts","lease_until","payload"},
            "human_reviews": {"status","owner"},
        }.get(name,set())
        check(rls and policy and read == (name in ACTIVE | {"qualification_runs"}) and insert == (name in ACTIVE | {"qualification_runs", "error_queue"})
              and not elevated and set(columns) == expected, name + " RLS and grants")
    constraints = db.execute("""
        SELECT conrelid::regclass::text, contype, pg_get_constraintdef(oid), convalidated
        FROM pg_constraint WHERE connamespace='leadpilot'::regnamespace
    """).fetchall()
    check(all(row[3] for row in constraints) and
          all(sum(r[1] == kind for r in constraints) >= n for kind,n in
              [('p',10), ('f',12), ('u',8), ('c',18)]), "validated PK, FK, unique and check constraints")
    for table, definition in [('lead_identities','UNIQUE (kind, value)'),
                              ('webhook_events','UNIQUE (source, event_id)'),
                              ('messages','UNIQUE (webhook_id)')]:
        check(any(r[0].endswith(table) and r[2] == definition for r in constraints),
              table + " unique key")
    indexes = db.execute("""
        SELECT c.relname, i.indisvalid AND i.indisready, pg_get_indexdef(i.indexrelid)
        FROM pg_index i JOIN pg_class c ON c.oid=i.indrelid
        WHERE c.relnamespace='leadpilot'::regnamespace
    """).fetchall()
    check(len(indexes) >= 31 and all(r[1] for r in indexes)
          and {r[0] for r in indexes if '(lead_id, created_at, id)' in r[2]} == ALL-{'leads'},
          f"{len(indexes)} valid indexes including child histories")
    with db.transaction():
        check(db.execute("SELECT pg_try_advisory_xact_lock(73021001)").fetchone()[0],
              "transaction-scoped advisory lock")


@contextmanager
def backend(values: dict, sensitive: list[str]):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = os.environ.copy()
    for key in SETTINGS:
        env.pop(key, None)
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app",
                             "--host", "127.0.0.1", "--port", str(port), "--no-access-log"],
                            cwd=ROOT / "backend", env=env, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=35) as api:
            for _ in range(80):
                if proc.poll() is not None:
                    raise RuntimeError
                try:
                    response = api.get("/health")
                    break
                except httpx.ConnectError:
                    time.sleep(.25)
            else:
                raise TimeoutError
            check(response.status_code == 200 and response.json() == {"status":"ok"}, "health 200")
            check(api.get("/api/v1/leads").status_code == 401, "unauthenticated CRM 401")
            api.headers["X-API-Key"] = values["LEADPILOT_API_KEY"]
            yield api
    finally:
        proc.terminate()
        logs = proc.communicate(timeout=10)[0]
        check(bool(logs) and not any(s.encode() in logs for s in sensitive),
              "captured backend logs contain no tested secrets or synthetic identifiers")


def main() -> None:
    values = dotenv_values(ROOT / ".env", interpolate=False)
    uri = values["DATABASE_URL"]
    check(values["LEADPILOT_ENV"] == "hosted", "hosted mode")
    validate_database_url(uri, "hosted")
    parts = conninfo_to_dict(uri)
    target = json.loads((ROOT / "secrets/setup.json").read_text())
    check(parts["host"] == target["host"] and parts["user"] == "leadpilot_app."+target["ref"],
          "approved target")
    with psycopg.connect(uri, autocommit=True, connect_timeout=15) as db:
        catalog(db)
    path = ROOT / "secrets/verification.id"
    if not path.exists():
        path.write_text(uuid4().hex)
    tag = path.read_text().strip()
    email = f"demo-{tag}@example.com"
    ig = dict(message_id="ig-"+tag, sender_id="demo-"+tag, email=email, text="Demo request "+tag)
    web = dict(submission_id="web-"+tag, email=email, message="Second channel "+tag)
    sensitive = [uri, parts["password"], values["LEADPILOT_API_KEY"], email, tag, parts["user"]]
    with backend(values, sensitive) as api:
        lead = None
        for source, body, expected in [('instagram',ig,'created'),('website',web,'linked'),
                                       ('instagram',ig,'replay')]:
            response = api.post("/api/v1/webhooks/"+source, json=body)
            receipt = response.json()
            replay = expected == "replay"
            check(response.status_code in (200,201) and receipt["duplicate"] == (response.status_code==200)
                  and (receipt["duplicate"] if replay else receipt["outcome"] == expected),
                  f"{source} {response.status_code} {expected}")
            if lead is None:
                lead = receipt["lead_id"]
                first = receipt
            check(receipt["lead_id"] == lead and (not replay or receipt == first | {"duplicate":True}),
                  "same lead and stable replay receipt")
        url = "/api/v1/leads/"+lead
        detail = api.get(url).json()
        check(len(detail["messages"]) == 2, "two messages before restart")
    with backend(values, sensitive) as api:
        check(api.get(url).json() == detail and len(api.get(url+"/activities").json()) == 2,
              "lead, two messages and two activities persist across restart")
    with psycopg.connect(uri, connect_timeout=15) as db:
        check(db.execute("""
            SELECT (SELECT count(*) FROM leadpilot.leads WHERE contact->>'email'=%s),
                   (SELECT count(*) FROM leadpilot.messages WHERE lead_id=%s),
                   (SELECT count(DISTINCT source) FROM leadpilot.webhook_events WHERE lead_id=%s),
                   (SELECT count(*) FROM leadpilot.webhook_events WHERE lead_id=%s)
        """,(email,lead,lead,lead)).fetchone() == (1,2,2,2), "database counts 1 lead, 2 messages, 2 sources, 2 events")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Stopped safely:", type(error).__name__, getattr(error, "sqlstate", None))
        sys.exit(1)
