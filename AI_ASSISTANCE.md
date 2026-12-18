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

## Phase 3 · OpenAI Codex

Codex implemented the Gemini adapter, prompt versions, evidence checks, LangGraph, scoring, proposed questions, APIs, worker, migration, tests and documentation. The original Prewise document was unavailable. The proposed rubric remains uncalibrated. The owner approved migration 003 following local checks and supplied credentials through masked local prompts. Codex applied only 003 and checked grants through the restricted login.

An isolated synthetic live smoke test returned a valid website and budget extraction using 785 reported tokens. The first hosted conversation exhausted three validation attempts and was retained for review. Diagnostic requests reproduced evidence alignment failures. Codex tightened instructions and allowed a single amount quote to support identical bounds. A separate synthetic hosted conversation returned 90 HOT, consultation, one attempt and 921 tokens. Replay persisted one run and two status changes for that lead. These individual outcomes are not comparative evaluation or a measure of accuracy. No real customer messages, calendar actions or deployment were performed.

Final verification passed 53 tests including the opt-in synthetic live smoke and separate local PostgreSQL regression tests. Python dependency consistency, frontend lint and production build passed.

## Phase 4 · OpenAI Codex

Codex read the supplied Prewise DOCX as reference and created the requirements matrix. The original is excluded. Codex authored the migration, queue, policy, simulated communication adapters, Calendar OAuth and REST provider, operator APIs, tests and runbooks. The owner approved migration 004 after local verification and provided administrator access through a masked one-time dialog. The hosted restricted login passed checks on eleven tables and 40 valid indexes.

Hosted synthetic cases used deterministic extraction fixtures, the real graph and database, real Gemini constrained selection for one Warm follow-up (147 tokens), simulated delivery and simulated calendar only. Booking replay, explicit confirmation, parking, handover, opt-out, injected failure, manual retry and two-process lease recovery passed. Scheduled times and lease expiry were advanced in verification. The job failure and error insert commit together. Direct inspection of the private error queue is unavailable to the restricted login.

An early test exposed a cap incorrectly blocking rescheduling. The fix separates requested meeting changes from automated outreach. Delayed Warm steps also retain their spacing. A live one-shot extraction failed strict evidence validation during regression testing. The strict check remains and a separate production-graph smoke exercises bounded retries. OAuth credentials and real Meet approval were unavailable. No invitations, real messages, deployment, remote push, dashboard or final evaluation set were produced.

Final isolated suite passed 85 tests with two opt-in live tests skipped. Separate live run had one transient single-call failure and one production graph success after two attempts (clarification). Frontend lint, build and Python dependency checks passed.

## Phase 4.5 · December 17, 2026 · OpenAI Codex

Codex resumed the approved Google Calendar test without repeating OAuth. The owner authorized the dedicated calendar, one 30-minute synthetic meeting, a Meet conference and cancellation. Read-only checks found no prior event or CRM attempt in that window. Codex added provider identity, attendee and video URL checks, a scoped booking verifier, a read-only audit and regression tests. No migration was applied.

Google and hosted Supabase verified one booking, a provider-issued Meet URL, idempotent replay, cancellation and retained audit history. The qualification fixture was deterministic. Both customer communications were simulated. No invitations or call participation occurred. The isolated backend suite passed 91 tests with two optional live Gemini tests skipped. The hosted test did not induce a network failure or exercise real rescheduling. Phase 5 was not started.

## Phase 5 · paired Gemini evaluation

Codex reviewed the assignment, authored synthetic transcripts and rubric-based labels, implemented the isolated runner and analysis, ran Gemini and generated the reports and figures. Labels were AI-assisted without independent human adjudication. After the original freeze, a schema test caught the misplaced consultation Boolean before W09 ran. Both label versions and score sets are retained. No prompts, production thresholds or hosted records changed.

The separate smoke used seven calls. The 60 paired cases used 136 attempts, including a recovered rate limit. Four V2 evidence failures exhausted retries and remain in the metrics. See [assessment](evaluation/reports/paired-01/assessment.md). All 15 evaluation tests and 91 backend tests passed, with two opt-in backend tests skipped. This run did not execute delivery or booking, deploy, push or start dashboard work.

## Phase 6 · operator console

Codex designed the React interface, typed API client, local session gateway, synthetic replay and Playwright scenarios. It used the existing production routers and scoring graph, with no changes to prompts, thresholds or migrations. Twenty archived V2 examples received fictional names and simulated enquiry dates. Browser checks used fixture extraction and an isolated simulated calendar. The embedded browser could not initialize, so Playwright used installed Edge. After correcting selectors and loading synchronization, all five browser scenarios passed. The desktop and mobile captures contain synthetic records only.

A separate live Gemini website smoke via the gateway returned HTTP 200, Hot and consultation in one attempt (9,700 ms). No delivery worker ran in that smoke. The backend suite passed 96 tests with two optional live tests skipped, and all 15 evaluation tests passed. Restricted persistent reads were exercised only on isolated local PostgreSQL. Hosted console operation and real Google writes were not tested. No real messages, calendar events, deployment or push occurred.

## 2026-12-17 - Phase 6.5 - hosted console verification

Codex refined workspace selection, session isolation, provider checks, the consultation calendar and qualification history. During hosted testing it identified a score display error caused by relying on JSON key order and mapped each contribution by name. Prompts, thresholds and database migrations were unchanged.

Codex used Playwright with Edge, isolated local tests and scoped readbacks under the restricted hosted role. The operator approved one specific Google booking and its cancellation. A temporary verification harness restricted writes to that test and kept credentials outside Git. The [verification report](docs/reports/phase-6-5.md) distinguishes live provider checks from offline regressions. No production messaging, deployment or push occurred.

## 2026-12-17 - Phase 7 documentation and audit

Codex read the private assignment, mapped requirements to code and evidence, drafted the PRD, rubric, reflection and walkthroughs, rendered diagrams and PDFs, and reviewed Git history, dependency metadata and offline regressions. It reused archived Gemini metrics. No fresh benchmark, hosted write or external publication was requested for this phase. The candidate must review claims and explain the design before submission.

## Final compliance refinement after publication

Codex implemented a cross-revision outreach cap using the existing transactional ledger, created offline execution and confidence analyses, added regression checks and updated publication status. The execution fixtures reconstruct archived fields and substitute synthetic validation failures where raw replies were discarded. No live evaluation, hosted operation or change to the original prompts, thresholds or paired data was needed. The candidate reviews these local changes before any push.

## Warm follow-up correction

Codex used the three blocked sequences in the archived execution baseline to diagnose exact service matching and dependent job handling. It implemented constrained category wording, a neutral fallback, audited cancellation and fresh synthetic tests. The rerun uses the same archived inputs and is a regression comparison. No live prompt comparison or external delivery was performed.
## 2026-12-18 · Phase 9 · Render demo preparation

Codex prepared an isolated Docker build, protected sandbox entry point and regression tests for evaluator access. Archived examples support a keyless demo. No live evaluation or hosted CRM access is required. Frontend build and lint passed. Offline backend tests passed 120 checks with eight skipped. Hosted verification and human review pending.
### 2026-12-18 · Public demo access

Codex added one-click access to isolated, temporary Render sandboxes and tested separation between two visitors and the operator. The local console keeps its existing sign-in requirement.
