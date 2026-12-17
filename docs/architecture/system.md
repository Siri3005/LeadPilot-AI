# Intake architecture

Solid paths run today. Dashed paths need later approval. The [React console](console.md) connects through an authenticated loopback gateway.

```mermaid
flowchart LR
  IG[Instagram simulator] --> API[FastAPI key check and channel schemas]
  W[Website simulator] --> API
  API --> N[Normalize into Enquiry]
  N --> I[Event replay and identity resolution]
  I --> R[Transactional repository]
  R --> DB[(Private PostgreSQL or local memory)]
  I --> H[Conflict case and provisional lead]
  H --> R
  CRM[Authenticated CRM reads] --> R
  DB --> G[Qualification trigger or sweep and LangGraph extraction]
  G --> D[Schema checks and deterministic scoring]
  D --> Q[Human reviews]
  H --> Q
  D -.-> C[Planned consent and action checks]
  C -.-> F[Planned follow-up or Calendar]
  Q -.-> O[Planned operator UI]
```

## Delivery sequence

```mermaid
sequenceDiagram
  participant S as Simulator
  participant A as FastAPI
  participant I as Intake service
  participant R as Repository
  S->>A: API key and source-specific JSON
  A->>I: Valid canonical enquiry
  I->>R: Begin serialized write, look up source and event ID
  alt Previously committed
    R-->>I: Stored hash and receipt
    I-->>A: Replay 200 or changed content 409
  else Unseen
    I->>R: Match exact identity keys
    alt No match or one distinct match
      I->>R: Create or enrich lead and bind free keys
    else Multiple matches
      I->>R: Create provisional lead without claiming keys
    end
    I->>R: Insert event, original message and activity
    I->>R: Add review and status changes when needed
    alt Commit succeeds
      R-->>A: 201 receipt through service
    else Storage failure
      R-->>A: Roll back and return 503
    end
  end
  A-->>S: HTTP response
```

Authentication rejects missing or wrong keys (401), and an unset or short server key disables protected routes (503). Invalid inputs return 422 without echoing submitted values. Public health indicates process liveness only. The app emits no request bodies, credentials or contact values to operational logs. Run without access logs and keep secrets out of URLs. Audit history is privileged CRM data.

## Normalization and consent

- Trim source IDs and keep case and internal characters. Website customer IDs must be stable and trusted, never session or form IDs. Names collapse whitespace and retain spelling. Names never identify leads.
- Trim and lowercase email including the local part. Accept a conservative ASCII subset. Preserve dots and plus tags. Phone strips spaces, parentheses and hyphens. Bare ten-digit mobiles starting 6–9 assume India (+91). Other countries require + and 8–15 digits, with no leading zero. Only Indian mobiles are supported for +91. Formatting does not verify ownership.
- Require an offset or Z on supplied ISO timestamps. Convert to UTC. Keep absent sent times null. History sorts by ingestion timestamp then UUID. Preserve message whitespace. Unknown contact fields stay null. Reject blanks and unknown input keys.
- Exact trimmed case-insensitive STOP, UNSUBSCRIBE or OPT OUT, or explicit opt_out=true, suppress the lead. This simulator does not infer free-form intent. A conflicting opt-out suppresses the provisional record and requires manual investigation before contacting any candidate. No outbound capabilities exist. Future actions must check unresolved conflicts, destination consent and current status immediately before dispatch.

## State machine

Every accepted change and its previous/new status share a transaction. OPTED_OUT is terminal. Every other state can enter OPTED_OUT or HUMAN_REVIEW, excluding self-transitions. Additional edges follow.

| From | Allowed destinations |
|---|---|
| NEW | QUALIFYING, PARKED |
| QUALIFYING | AWAITING_CLARIFICATION, SCORED, PARKED |
| AWAITING_CLARIFICATION | QUALIFYING, PARKED |
| SCORED | QUALIFYING, FOLLOW_UP_SENT, BOOKING_PENDING, PARKED |
| FOLLOW_UP_SENT | BOOKING_PENDING, PARKED, QUALIFYING |
| BOOKING_PENDING | MEETING_BOOKED, PARKED |
| MEETING_BOOKED | CLOSED |
| PARKED | QUALIFYING, CLOSED |
| HUMAN_REVIEW | HANDED_OVER, CLOSED |
| HANDED_OVER | CLOSED |
| CLOSED | No additional edges |

Transitions are internal. They do not dispatch, schedule or assign work. The [Phase 3 worker](qualification.md) extracts evidence, applies Python policy and queues uncertain or sensitive cases for review. Future operators must resolve provider failures after bounded retries.

## Phase 4 amendments

The [action workflow](actions.md) implements the formerly planned post-qualification paths. Manual review may transition to PARKED or QUALIFYING under controlled resolution. A cancelled booked meeting may transition to PARKED. Ordinary transitions out of OPTED_OUT remain forbidden. Only an audited affirmative preference can restore PARKED and a new enquiry is required. See [operator API](actions-api.md).
