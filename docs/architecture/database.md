# PostgreSQL data dictionary

[Migration 001](../../database/migrations/001_intake.sql) creates the private leadpilot schema. All rows have UUID id (PK) and created_at (timestamptz). All child tables use lead_id referencing leads.id, optional only for errors. No cascading deletion. All timestamps represent instants and the API returns UTC.

```mermaid
erDiagram
  leads ||--o{ lead_identities : owns
  leads ||--o{ webhook_events : receives
  leads ||--o{ messages : retains
  leads ||--o{ activity_logs : records
  leads ||--o{ human_reviews : requires
  webhook_events ||--o| human_reviews : opens
  webhook_events ||--|| messages : produces
  webhook_events o|--o{ activity_logs : correlates
  leads ||--o{ qualification_runs : evaluated
  leads ||--o{ follow_ups : schedules
  leads ||--o{ meetings : books
  leads o|--o{ error_queue : affects
```

| Relation | Fields and constraints |
|---|---|
| leads | contact JSON object with nullable name/email/phone, optional owner UUID, status enum, updated_at and opted_out_at required exactly when opted out |
| lead_identities | Unique (kind,value) for normalized email, phone or scoped channel identifier |
| webhook_events | Unique (source,event_id), SHA-256 fingerprint, unique correlation_id UUID, outcome created/linked/review |
| messages | Unique webhook_id, source matching parent, optional external_id and sent_at, raw content, contact snapshot, opt_out signal |
| activity_logs | Optional webhook_id with matching correlation_id and lead, action, previous_status, new_status, outcome. Internal transitions generate an independent correlation UUID |
| human_reviews | Unique webhook_id, reason, candidates JSON UUID snapshot, optional owner, open/resolved status. Candidate references are evidence without FK enforcement |
| qualification_runs (reserved) | data JSON for contact, company, location, service, integer budget bounds in stated currency units, currency, timeline, authority and missing fields. Optional confidence 0–1 and score JSON with grade, reason and signals |
| follow_ups (reserved) | due_at and pending/sent/cancelled status |
| meetings (reserved) | starts_at and pending/booked/cancelled status |
| error_queue (reserved) | correlation_id, code, nonnegative attempts and optional retry_at |

Every child has a lead/time index. Other indexes cover identity and event uniqueness, lead ordering and status, event activity and pending due times. Application validation supplies JSON structure beyond SQL checks. Owner UUIDs await a future operator directory.

## Supabase setup

**Approval gate.** Target LeadPilot-AI, database postgres. Confirm the project reference in Dashboard → Connect and explicitly approve both [001_intake.sql](../../database/migrations/001_intake.sql) and [002_app_login.sql](../../database/setup/002_app_login.sql) before running either. Never share the connection URI, passwords, keys or screenshots of credentials. The second script is for initial provisioning, separate from schema migrations.

### Compatibility review

001 runs in one transaction, uses built-in UUID generation, a private schema with qualified repository queries, enum and JSONB checks, unique and composite keys, indexes, RLS policies and grants to a NOLOGIN group. It requires CREATE on the database and role administration privileges. The ten tables are new. A name collision should stop setup, never drop or replace existing objects. Keep leadpilot outside exposed Data API schemas. The app inherits SELECT and INSERT on six active tables and UPDATE on four lead columns. The four reserved tables have no application grants. Policies permit all rows for that group, so this is backend isolation for one project, not tenant isolation.

The [shared session pooler](https://supabase.com/docs/guides/database/connecting-to-postgres) uses port 5432. Psycopg opens one connection per transaction. Writes use READ COMMITTED and pg_advisory_xact_lock with a five-second lock timeout. Commit or rollback releases the lock. Reads use repeatable-read snapshots. No session state must survive reconnection. See verification status below for target checks.

### Before approval

1. In LeadPilot-AI open Connect → Session pooler. Record the exact host and project reference privately. Do not copy the administrator URI into .env.
2. Download the project's CA certificate from Database Settings → SSL configuration. Save it as secrets/supabase.crt under the repository root. See [Supabase TLS guidance](https://supabase.com/docs/guides/platform/ssl-enforcement). Keep hostname and certificate verification enabled. If trust validation fails, stop and check the CA chain for the selected pooler.
3. Review the two SQL files and confirm the target and approval. The project owner reports completing both SQL files. Do not repeat them.

### Automated handoff after provisioning

The project owner has confirmed the hosted migration and login. Do not repeat those steps. The local ignored secrets/setup.json supplies host and ref only. The one-time scripts/setup_hosted.py prompts through a masked local window, verifies TLS and role flags, uses libpq password management with SCRAM, then atomically replaces the root .env. It refuses existing configuration. If interrupted, preserve .env.pending for recovery and do not repeat the password change blindly. Never paste credentials into chat.

The scripts/verify_hosted.py check uses only the restricted URI. It keeps a stable synthetic run ID under secrets/ and retains the two synthetic enquiries. The check captures backend output in memory and checks selected sensitive values. It does not inspect Supabase infrastructure logs.

### Manual provisioning reference for a fresh project only

1. In the selected project's SQL Editor use a new query as postgres. Run the entire 001 file once. If any error occurs, stop. Check the target and privileges without deleting anything.
2. In a second new query run the complete 002 file once. This creates an inheriting login with no password and grants the backend group. It owns no schema or tables. Do not add grants to anon, authenticated or service_role.
3. Set its password privately using local psql. Generate a random 40+ character alphanumeric password in a password manager. Replace HOST and REF with the exact values from Connect. Run from the repository root in PowerShell. The first hidden prompt takes the project database administrator password. At the psql prompt execute the two following commands. Enter the new application password twice when prompted. Never put passwords in SQL Editor history or command arguments.

```powershell
$env:PGSSLMODE = 'verify-full'
$env:PGSSLROOTCERT = (Resolve-Path .\secrets\supabase.crt).Path
& 'C:\Program Files\PostgreSQL\19\bin\psql.exe' -X -W -h HOST -p 5432 -U postgres.REF -d postgres
```

```text
\password leadpilot_app
\q
```

4. In the **root .env** retain the generated API key, change LEADPILOT_ENV to hosted and replace the commented DATABASE_URL line with the following template filled in locally. Use the restricted password only. Percent-encode any reserved characters offline. Use the absolute CA path with forward slashes. Clear stale process overrides before starting a new backend process.

```dotenv
LEADPILOT_ENV=hosted
DATABASE_URL=postgresql://leadpilot_app.REF:APP_PASSWORD@HOST:5432/postgres?sslmode=verify-full&sslrootcert=C:/path/to/LeadPilot_AI/secrets/supabase.crt
```

5. Use only this restricted URI for verification. Check current role, membership, absence of elevated privileges, schema and ten tables, constraints, valid indexes, RLS and effective grants. Run a transaction-scoped advisory lock probe. Start FastAPI with access logging disabled. Check health and authenticated reads. Send one synthetic Instagram event, a website event with matching email, then replay Instagram. Check one matching lead, two distinct messages and events, restart and repeat reads. Inspect captured application logs for secret or contact leakage without displaying raw logs. Keep synthetic records. Do not run database integration tests against this database.

### Verification status

Phase 2 verified an isolated local PostgreSQL 19 cluster. A password-free TLS 1.3 handshake verified the selected pooler hostname and project CA. Catalog checks passed on the isolated local cluster. Hosted verification passed separately using the restricted login. All ten tables had active RLS and the expected backend policy, effective table and update privileges matched the migration, and the checks found validated constraints, key uniqueness, 31 valid indexes and a working transaction advisory lock. HTTP returned 201 for Instagram, 201 for a website match and 200 for replay. After restarting FastAPI, the same lead, two messages and two activities remained. A direct query confirmed one matching lead and two events from distinct sources. Health returned 200 and unauthenticated CRM access returned 401 on both starts. Neither captured application log contained the tested secrets or synthetic identifiers. Provider logs were outside the scope of this check. TEST_DATABASE_URL is process-only and reserved for a separate disposable local database.

## Phase 3 migration

The preceding six-table grants describe migration 001. After explicit approval, 003 added a nullable revision hash and UNIQUE(lead_id,revision) on qualification_runs, SELECT and INSERT on that table and INSERT only on error_queue for leadpilot_backend. Existing RLS remains active. No additional UPDATE or DELETE privilege was granted. The hosted restricted login passed grant and uniqueness checks. Earlier scripts/verify_hosted.py checks now expect the Phase 3 grants.

qualification_runs.data holds the validated facts, evidence, updated and conflicting fields, gaps, prompt version, model, usage per attempt, elapsed milliseconds, confidence reasons, routing explanation and proposed questions. score holds points, nullable grade, signal contributions and a reason. A blocked invocation may have SQL NULL score. confidence is separate. error_queue stores a generic failure code, correlation ID and attempt count without raw provider errors. activity_logs retains transitions tied to webhook IDs. See [workflow](qualification.md).

## Phase 4 migration

After local migration and permission checks, the owner approved 004_actions.sql for LeadPilot-AI. It preserves the original rows and extends follow_ups with a unique action_key, kind, revision, detailed state, attempts, lease_until and JSON payload. Treat state and delivery audit as authoritative. The legacy status is only a compatibility summary. meetings.details holds calendar type, provider ID, end, action, link when returned and conference status. Unique indexes limit active bookings per lead and start time. The application also checks interval overlap. human_reviews updates are limited to status and owner.

The eleventh table action_events is append-only for the application. It stores lead, optional action reference, correlation ID, timestamp, event and JSON details including consent and review evidence. An action has at most one simulated delivery. Existing inbound messages remain unchanged. All eleven tables passed hosted RLS and grant checks, with 40 valid indexes. The restricted application cannot read error_queue. A failed job and its error insert are committed together.
