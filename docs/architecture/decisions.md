# Architecture decisions · Phase 2

## 001 · Transaction boundary

Keep one modular FastAPI application. One typed repository session spans lead, identity, event, message, activity and review writes. Psycopg uses the direct Supabase PostgreSQL connection so no service-role API token or multi-request transaction is needed. Memory uses a process lock and copy-on-write snapshot for development. Use one worker in memory mode. Restart loses data.

PostgreSQL writers take one transaction advisory lock before reads under READ COMMITTED. After waiting, each statement sees newly committed rows. Unique keys also protect event and identity claims. The simple lock limits write throughput. All writers must follow this protocol. Revisit sorted per-key locks and connection pooling after load measurement. Reads use repeatable-read snapshots.

## 002 · Replay and failure

Fingerprint the normalized enquiry with SHA-256 including original message text and nullable source time, excluding generated IDs and receipt time. Keep serialization stable or version it before schema changes. Matching replays return the original receipt with duplicate=true and no extra audit records. Changed content under the same source/event key returns 409. A new event from an existing customer appends history. On database failure the client retries the same key and body. A lost response after commit is safe to replay. No failed-event row survives rollback. The reserved error queue is for later asynchronous work.

## 003 · Identity and trust

Use globally unique email and phone keys and source-scoped external IDs. Retain the first known primary contact and fill blanks. Additional reliable identifiers become aliases. Conflicting owners produce a separate provisional lead, a message and an open case with candidate UUIDs. Existing leads remain unchanged. Anonymous submissions create independent leads. These rules assume trusted synthetic contacts. Verify actual identifier ownership and webhook authenticity before real use.

## 004 · Access boundaries

Use a private schema with RLS and a backend group role. Keep the ten requested tables because histories, future jobs, meetings and review decisions each have distinct retention, permissions and lifecycles. Only six tables are writable by the current app. The shared key is for local simulation. Future deployment requires individual authorization, key rotation, request limits, retention controls and a verified provider adapter.

## 005 · Phase 3 durable processing

Use committed messages as the durable inbox and immutable runs as completion receipts. This avoids a second queue write during webhook handling. The trigger is synchronous and the same graph can be driven by a separate bounded sweep. Do not keep a database connection open while waiting for the model. Recheck the revision, lead and reviews under the existing advisory write lock before storing results. Concurrent workers may pay for redundant extraction but cannot commit duplicate proposals. Add leases and a pending-work index if volume grows.

## 006 · Evidence and commercial policy

Gemini extracts typed facts and literal evidence. Python validates quotes and numeric amounts, computes completeness and scores, and owns consent, routing and transitions. Clarifications use deterministic short templates. This keeps score manipulation outside the model contract. Review outcomes keep original CRM identities intact. Historical proposals are evidence only, never scheduled actions. Model outputs can still be semantically incorrect. Evaluate the two prompts independently before making a quality comparison.

## 007 · Durable actions and simulation

Reuse follow_ups as the durable action queue, meetings for reservations and a separate append-only event table for audit, consent and outbound messages. This prevents outbound text entering model history as customer evidence. Use a separate policy and execution layer after the LangGraph decision to keep external work outside qualification. A scheduled job is not a receipt. Simulated delivery writes are transactional. External booking uses stable IDs and lookup before repeat writes, with an explicit unknown outcome. Keep the globally serialized database write path for this workload. Production-scale concurrency would require per-lead locks, queue pagination and additional provider reconciliation.
