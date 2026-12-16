# Phase 3 · qualification

```mermaid
flowchart LR
  W[Authenticated simulators] --> I[Transactional CRM intake]
  I --> M[(Messages and identities)]
  M --> S[Bounded worker sweep]
  A[Authenticated trigger] --> G[LangGraph]
  S --> G
  G --> P[Redacted prompt and Gemini]
  P --> V[Pydantic and evidence checks]
  V --> D[Python policy]
  D --> T[Recheck snapshot under write lock]
  T --> R[(Run, status audit, review or error)]
  R --> Q[Authenticated result APIs]
```

## LangGraph

```mermaid
flowchart TD
  load -->|cached| done
  load --> consent
  consent -->|opt out or blocked| persist
  consent --> guard
  guard -->|unsafe or oversized| persist
  guard --> extract
  extract -->|provider failure| failure
  extract --> validate
  validate -->|invalid| failure
  failure -->|bounded retry| extract
  failure -->|exhausted| persist
  validate --> complete --> score --> confidence --> route
  route -->|missing information| clarify --> persist
  route -->|recommendation, review or suppression| persist
  persist --> done
```

## Operations

Ingestion returns its original receipt immediately after commit. The committed message log doubles as a durable inbox. From backend, run `..\.venv\Scripts\python.exe -m app.worker` for one sweep of up to 20 pending leads. It will process historical pending conversations too. Only run this on authorized synthetic data. No scheduler is installed. A later sweep picks up interrupted or stale work. The authenticated POST performs the same graph synchronously for one lead. No retry daemon, messages or calendar calls exist.

Revision hashes use ordered message UUIDs. Late opt-outs and protected workflow changes can invalidate an earlier recommendation. Run rows are immutable. The worker loads history and open cases in memory for each lead, suitable for this small evaluation only. Model input is limited to eight messages of up to 1500 characters plus selected prior fields. Oversized messages or initial histories beyond the window go to review. Service, timeline and budget updates require explicit correction markers. Conflicting identities and new unverified contacts never change CRM identity through extraction.

Guardrails scan for opt-outs, instruction manipulation, secret requests, inappropriate content, sensitive identifiers and discount or commitment requests. Model risk flags provide a second check. Patterns can miss obfuscation or overblock ordinary language. Contact metadata stays local. Email, phone patterns and known names are masked in text. This is best-effort redaction, not anonymization. Evidence and original messages remain restricted CRM data. LangSmith tracing is disabled for graph invocation.

One provider attempt has a 30-second HTTP timeout. At most three calls including repair, with 250 and 500 ms backoff. The SDK retry limit is one per call. Exhausted invalid output produces a review. Provider exhaustion creates an error_queue entry and review for manual triage. No synthetic fallback. Replaying the same snapshot returns the recorded outcome, including failures. Automatic recovery of terminal errors requires future operator tooling.

The write transaction stores the run, proposed questions, review/error when needed and status changes. Latency measures through decision construction before final insert and commit. Token counts come from SDK responses only. A failure before any provider call has no model usage. Additional status edge SCORED → QUALIFYING allows a new enquiry. Suppression and review outrank commercial classification. Nothing sends a message or reserves a slot.
