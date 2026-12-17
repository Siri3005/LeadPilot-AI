# Pre-publication review | 17 December 2026

**Decision: keep the repository local pending owner review.** No active credential was identified. One machine-specific Windows account path appeared in the database setup example in earlier commits. The current guide uses a generic path. Anyone receiving the full history can still read the original path. Decide whether to accept this disclosure or authorize separate remediation before publishing. History has not been rewritten.

## Scope and findings

- Reviewed the nine pre-documentation commits, including reachable and reflog object content, path inventory, commit messages and author metadata. The author uses a no-reply address. Git still exposes the author display name and timestamps.
- Compared current configured database and API values, Google client and token material and the private calendar identifier against repository content without emitting their values. Checked common key, authenticated URI, OAuth, JWT, private-key and Meet URL patterns. Matches were construction code, examples, fixture inputs and a calendar suffix check. No real Meet URL was identified.
- The tracked environment example has empty or placeholder credentials and non-secret defaults. The live environment, credential directory, virtual environment and private assignment are excluded. Check these exclusions again before every release.
- Reviewed nine distinct historical PNGs, including the current dashboard, synthetic lead, mobile, evaluation and masked persistence captures. The two restart images show the same state. Synthetic names and a test identifier remain visible. Evaluation records use fictional messages and example addresses. No real customer was identified. Charts summarize the archived experiment.
- These are local pattern, known-value, metadata and visual checks. They cannot prove absence of every form of sensitive information. Do not attach local browser traces, developer logs, raw cloud exports or the original brief.

## Dependency and asset review

Reviewed the frontend lockfile and installed Python package license metadata. React and Recharts declare MIT, Lucide React declares ISC and Inter declares OFL-1.1. The lockfile also includes Apache, BSD, MPL and other licenses. Python dependencies include MIT, BSD, Apache and MPL packages. Psycopg and its binary distribution declare LGPL-3.0-only. The project uses package managers rather than committing installed libraries. The diagrams are generated from repository Mermaid, charts from the synthetic benchmark and screenshots from the console.

No repository license was added. Confirm ownership and assignment publication rights first. Preserve third-party notices, check bundled fonts, icons and binary redistribution obligations separately before shipping a built archive. This metadata review does not grant rights to the private brief or constitute a legal opinion.

## Release checklist

1. Review the [matrix](../product/requirements.md), accuracy claims, author metadata, historical path and screenshots. Confirm the deadline and any restrictions on public code.
2. Decide on licensing and historical metadata. Never rewrite shared history without authorization. If a real credential is later found, stop publication and revoke or rotate it before cleanup.
3. Record the [demo](../product/video.md) with simulated delivery. Inspect the recording for private tabs, notifications and secrets.
4. After explicit permission, publish the reviewed commit to a new public GitHub repository. Check a clean clone, diagram rendering, PDF downloads and video access while signed out.
5. Send the repository, video and [submission index](../submission.md) links through the agreed channel. Keep the original assignment private.

## Phase 7 offline checks

The documentation pass ran 94 backend tests successfully with eight skips (six local database and two optional live tests), 15 offline evaluation tests and five Edge scenarios. Lint and the TypeScript/Vite build passed. The browser suite started the local fixture server. No hosted write, new booking or fresh live benchmark was needed. The [earlier hosted run](phase-6-5.md) includes separate disposable PostgreSQL test coverage.
