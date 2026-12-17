# Pre-publication review | 17 December 2026

**Published on 17 December 2026.** [Public repository](https://github.com/Siri3005/LeadPilot-AI) was verified anonymously at commit 1cf4114. No license was added. The pre-publication review and release checklist below describe that original release. Later local refinements require separate approval before pushing.

## Phase 7.5 history cleanup

Before rewriting, a user-encrypted Git bundle was saved outside the checkout. Decryption, bundle integrity and the original branch tip were checked. Keep the recovery copy private. It contains the earlier history and must never be uploaded.

Seven historical versions of the database guide contained a workstation-specific certificate path. The authorized rewrite replaced that prefix with the generic example already used in the current guide. Two original commits were unaffected. Seven affected commits and one descendant acquired new IDs. Every rewritten commit retained its author, committer, timestamps and message. Per-commit comparisons found no other file differences. The pre- and post-rewrite tip trees were identical.

The prior branch history is no longer reachable from local references or reflogs. The two local tooling tree references already used the sanitized guide. Git integrity checks passed. This is a publication cleanup, not a secure erase of local storage. Publish only the reviewed main branch. Do not mirror repository internals or upload a working-directory archive.

## Published GitHub metadata

- **Name** — LeadPilot-AI
- **Description** — An agentic AI lead qualification and CRM automation platform with Gemini, LangGraph, Supabase and Google Calendar integration.
- **Topics** — agentic-ai, langgraph, gemini, fastapi, react, supabase, crm, lead-qualification, ai-evaluation, human-in-the-loop

## Scope and findings

The Phase 7.5 rescan found no configured secret or workstation path in publishable history. The nine distinct screenshot objects matched the previously inspected images. All three approved PDF files retained their exact bytes. Local rendering checked the README, submission guide, six screenshots and four diagrams. A sandbox check with provider credentials removed returned 20 seeded leads and opened the evaluation archive. After publication, anonymous cloning, rendered README and index checks, and document downloads passed. All 186 published file hashes matched the reviewed tree.

- Reviewed the nine pre-documentation commits, including reachable and reflog object content, path inventory, commit messages and author metadata. The author uses a no-reply address. Git still exposes the author display name and timestamps.
- Compared current configured database and API values, Google client and token material and the private calendar identifier against repository content without emitting their values. Checked common key, authenticated URI, OAuth, JWT, private-key and Meet URL patterns. Matches were construction code, examples, fixture inputs and a calendar suffix check. No real Meet URL was identified.
- The tracked environment example has empty or placeholder credentials and non-secret defaults. The live environment, credential directory, virtual environment and private assignment are excluded. Check these exclusions again before every release.
- Reviewed nine distinct historical PNGs, including the current dashboard, synthetic lead, mobile, evaluation and masked persistence captures. The two restart images show the same state. Synthetic names and a test identifier remain visible. Evaluation records use fictional messages and example addresses. No real customer was identified. Charts summarize the archived experiment.
- These are local pattern, known-value, metadata and visual checks. They cannot prove absence of every form of sensitive information. Do not attach local browser traces, developer logs, raw cloud exports or the original brief.

## Dependency and asset review

Reviewed the frontend lockfile and installed Python package license metadata. React and Recharts declare MIT, Lucide React declares ISC and Inter declares OFL-1.1. The lockfile also includes Apache, BSD, MPL and other licenses. Python dependencies include MIT, BSD, Apache and MPL packages. Psycopg and its binary distribution declare LGPL-3.0-only. The project uses package managers rather than committing installed libraries. The diagrams are generated from repository Mermaid, charts from the synthetic benchmark and screenshots from the console.

No repository license was added. Confirm ownership and assignment publication rights first. Preserve third-party notices, check bundled fonts, icons and binary redistribution obligations separately before shipping a built archive. This metadata review does not grant rights to the private brief or constitute a legal opinion.

## Original release checklist (historical)

1. Review the [matrix](../product/requirements.md), accuracy claims, author metadata, historical path and screenshots. Confirm the deadline and any restrictions on public code.
2. Keep the repository unlicensed for this release. If a real credential is later found, stop publication and revoke or rotate it before cleanup.
3. Record the [demo](../product/video.md) with simulated delivery. Inspect the recording for private tabs, notifications and secrets.
4. After explicit permission, publish the reviewed commit to a new public GitHub repository. Check a clean clone, diagram rendering, PDF downloads and video access while signed out.
5. Send the repository, video and [submission index](../submission.md) links through the agreed channel. Keep the original assignment private.

## Phase 7 offline checks

The documentation pass ran 94 backend tests successfully with eight skips (six local database and two optional live tests), 15 offline evaluation tests and five Edge scenarios. Lint and the TypeScript/Vite build passed. The browser suite started the local fixture server. No hosted write, new booking or fresh live benchmark was needed. The [earlier hosted run](phase-6-5.md) includes separate disposable PostgreSQL test coverage.
