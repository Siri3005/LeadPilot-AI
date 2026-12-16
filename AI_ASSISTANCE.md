# AI assistance log

Record each significant AI-assisted change with date, tool, task, accepted edits, verification, unresolved risks and human review status. Exclude credentials and customer data.

## 2026-12-16 · Phase 1 · OpenAI Codex

Codex inspected the workspace, ran Git and package tooling, adapted the Vite starter, authored the health endpoint and test, and drafted project documentation. The proposed architecture and roadmap require human review. No production data or provider integrations were used.

Verification scope includes pytest, dependency consistency, frontend lint and build, and local HTTP smoke checks. See the Phase 1 delivery report for command outcomes. Human review pending.

## 2026-12-16 · Phase 2 · OpenAI Codex

Codex wrote the canonical schemas, simulator routes, repositories, status and ingestion services, SQL migration, synthetic fixtures, tests and architecture documents. Tests exposed validator shadowing and a fixture helper argument collision. Both were corrected. Local PostgreSQL 19 with a restricted role passed all three integration checks. The full suite passed 19 tests. The default run passed 16 with three database skips. Both runs emitted the Starlette HTTPX deprecation warning. Dependency consistency, frontend lint, build and local HTTP replay checks passed.

Live Supabase and real integrations were not exercised. Human review of role grants, identity assumptions and the eventual outbound consent policy remains pending.

## Phase 2.5 · OpenAI Codex

Reviewed migration 001 and repository transaction semantics against Supabase connection guidance. Prepared restricted login SQL, allowlisted root dotenv loading, connection guardrails, Git exclusions, tests and setup instructions. Generated a local development key without displaying it. Local checks passed (19 tests, three database skips, one existing deprecation warning). Phase 2 local PostgreSQL results do not verify Supabase. These initial checks preceded hosted approval.

After approval, the project owner applied both SQL files. Codex prepared and ran the local masked setup and hosted verification scripts. The administrator password was entered by the owner for one-time restricted password setup. The restricted login passed hosted TLS, catalog, RLS, grant and advisory lock checks. Two synthetic enquiries and one replay produced one lead and two messages across a backend restart. Captured backend logs passed targeted checks. Provider logs were not inspected. The separate local PostgreSQL regression suite passed 22 tests with one Starlette deprecation warning. Dependency consistency passed. No Phase 3 work was performed.
