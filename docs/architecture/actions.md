# Phase 4 action execution

```mermaid
flowchart TD
  I[Instagram and website simulators] --> C[(CRM messages)]
  I -->|sensitive or identity conflict| H[Operator review]
  I -->|opt out or reply| X[Suppress or supersede jobs]
  C --> G[LangGraph evidence and scoring]
  G -->|risk or error| H
  G --> P[Persist decision and plan in one transaction]
  P -->|Hot| O[Calendar offer]
  P -->|Warm with consent| F[Constrained Gemini follow-up]
  P -->|Cold| N[Park or consented nurture]
  P -->|Incomplete| Q[Clarify then reconsider]
  O --> W[Durable queue and lease]
  F --> W
  N --> W
  Q --> W
  W --> E[Recheck consent, reviews and revision]
  E --> D[Simulated channel or calendar port]
  D --> A[(Meeting and delivery audit)]
  D -->|failure| R[Backoff or operator recovery]
  H -->|controlled correction| G
```

## Booking

```mermaid
sequenceDiagram
  participant C as Customer simulator
  participant W as API and worker
  participant D as PostgreSQL
  participant P as Calendar
  W->>P: Read free/busy
  W->>D: Save up to three options and expiry
  W-->>C: Simulated offer
  C->>W: Confirm one exact timestamp
  W->>D: Persist unique booking job
  W->>P: Look up stable event ID
  alt Matching event already exists
    P-->>W: Reconcile existing event
  else No event and outcome known
    W->>P: Recheck availability then create with stable ID
    P-->>W: Provider result and conference status
  end
  W->>D: Persist meeting, status and simulated confirmation
  W-->>C: Confirmation after successful persistence
```

## Consent and cadence

Use only synthetic customers. An inbound enquiry permits a contextual clarification or consultation offer. A booking additionally requires explicit confirmation of a listed slot. The authenticated operator records that simulated selection. Rescheduling also requires fresh confirmation. Cancellation of an existing appointment is a service operation and remains possible during suppression. Opt-out never silently deletes a meeting.

Marketing defaults off. An operator records affirmative consent and its source before Warm scheduling or optional nurturing. New messages cancel outstanding outreach and invalidate the prior decision. The worker requalifies new revisions. A recorded opt-out blocks outbound activity, including pending offers. An explicit opt-in records the operator, restores a parked status and requires a fresh enquiry before resumption. Historical messages remain in the CRM. Operator identity comes from backend configuration, never the request body. Open candidate conflicts block all affected leads.

Warm jobs run at 24 and 72 hours from qualification or later consent by default. A delayed first delivery shifts the second to preserve their interval. Retryable failures wait for the first job. Terminal failure atomically cancels its scheduled successor with a prerequisite_blocked audit reason. On claim, a legacy second job with a missing, failed, cancelled or uncertain prerequisite is cancelled too. Manually retrying the first never revives a cancelled second job. FOLLOWUP_HOURS allows one or two distinct positive increasing offsets. Two opportunities balance response time with fatigue. The last step parks the lead. Cold leads park immediately unless NURTURE_DAYS is at least 7 and consent exists, in which case one nurture precedes parking. These are design assumptions. A maximum of three automated outreach deliveries per conversation revision applies, with at most two Warm messages. Explicitly requested appointment changes and their confirmations are separate transactional exchanges. No new delivery is permitted after suppression. An unanswered clarification parks after 72 hours and logs a conservative provisional grade based on expressed buying or consultation intent. A new reply supersedes the timer.

Gemini chooses only a greeting and next question from approved codes using service, intent, missing information and three redacted messages. The renderer selects only approved category labels. It matches a complete category before an optional qualifier such as "with" or "for" and discards the qualifier. Unrecognized wording on an otherwise eligible lead uses "your earlier enquiry". Missing or flagged input fails closed. This does not expand the configured service catalog or override review. No commercial claims are approved. Audit rows contain synthetic bodies, delivery status, model metadata and correlations. They are private CRM records. Operational output uses counts only. Inbound and outbound histories are separate so simulated replies never masquerade as customer evidence.

## Reliability and recovery

The qualification run is the proposal. Action rows in follow_ups carry a unique key, immutable revision and detailed state. The worker claims due records under the existing database advisory lock, commits a 90-second lease, then rechecks the claim and eligibility before execution. Stale claims cannot commit a second delivery. Simulated delivery, audit and status changes commit atomically. The current implementation scans jobs and serializes final writes, including calendar calls. It favors simple correctness at evaluation volume. Long calls may cause lock timeouts. Callers replay failed ingestion with the original event ID. Pending work survives outages and resumes on the next sweep.

Transient failures retry at 30 and 60 seconds plus up to 10 seconds jitter. Attempt three or a permanent error writes the error queue and marks failed. Unknown calendar outcomes require operator review. Look up the provider event first. Matching event IDs are reconciled. Uncertain absent Google events are never blindly inserted again. Recheck external state before retrying. Error queue rows are insert-only for the application. Failed/unknown job views are the operator recovery surface. Do not assume exactly-once provider delivery. Another calendar client can still introduce a conflict after free/busy checks.

Booking defaults to weekdays 10–18 Asia/Kolkata, 30 minutes, 14 days. Offers expire after at most 24 hours and past slots are rejected. A stable provider ID is derived from the booking action. Replays return the same job. The simulated calendar also checks CRM reservations across restarts. Provider events and Meet links are distinct. A pending or unavailable conference is not a confirmed video link. See [Google setup](calendar.md) and [API examples](actions-api.md).

## Outreach ceiling

An initial consultation offer, clarification message, Warm follow-up or nurture message consumes one unit on committed delivery. The default LEAD_OUTREACH_LIMIT is six across all revisions of a stored lead. This allows two full three-message cycles while bounding repeated enquiries. It is an operational assumption. Changing channels, requalifying or restoring consent does not reset the count. A separate lead record has its own count. Zero, negative or malformed values block new outreach. Set the same value on every API and worker process.

The existing revision guard still blocks new outreach after three deliveries in the revision. Its conservative ledger includes transactional deliveries too. The overall ceiling excludes appointment confirmations, requested changes, rescheduling offers linked to existing meetings and cancellations. Confirming an already delivered offer consumes no extra outreach unit. Consent, opt-out and review checks still apply. A parked action, a retry without delivery and an error do not consume units.

The policy joins existing delivery events to their actions, counting unknown provenance conservatively. Planning records outreach_limited instead of rolling back qualification. Claim and final execution repeat eligibility checks. The memory write lock or PostgreSQL advisory transaction lock serializes the final count and simulated delivery. Excess queued jobs are cancelled. Retain delivery history to preserve the count. No schema migration is needed.
