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

1. Use a **fresh disposable** PostgreSQL or Supabase database. Inspect the migration first. A database administrator needs schema and role creation privileges. Run the complete SQL once in the SQL editor or via psql with ON_ERROR_STOP. It creates a cluster-wide group role named leadpilot_backend. A collision aborts the transaction. Do not reuse an existing privileged role.
2. Provision a dedicated LOGIN with a generated password through secure administrative tooling. Grant membership using `GRANT leadpilot_backend TO your_app_login`. Use an inheriting role without superuser, ownership or BYPASSRLS. Do not grant membership to anon or authenticated. Keep leadpilot outside exposed API schemas.
3. Set DATABASE_URL in the backend process to that login's direct PostgreSQL URI with TLS certificate verification for remote hosts. Use provider connection details, URL-encode secrets and configure the trusted CA. No Supabase REST keys are needed. Never share the URL with Vite.
4. To exercise the database tests set TEST_DATABASE_URL separately to a **disposable migrated database** using the restricted login. Run pytest from backend. Tests insert synthetic records and leave them for inspection. Without this variable three database tests skip. Never use a production database for tests.
5. Check that the role has active RLS and no DELETE access. Only leads supports limited column updates. A configured connection failure returns 503. Restart the API after environment changes.

Local PostgreSQL 19 was exercised. Hosted Supabase networking, certificate setup and provider-specific privileges remain unverified.
