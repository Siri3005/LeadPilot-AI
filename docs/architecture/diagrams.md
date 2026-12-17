# LeadPilot AI architecture

## System architecture

[Open SVG](system.svg)

```mermaid
flowchart TD
  IG[Instagram simulator] & Web[Website form simulator] --> A[FastAPI • authentication and Pydantic]
  UI[React operator console] --> G[Local session gateway] --> A
  A --> N[Normalize • resolve identity • deduplicate]
  N --> D[(CRM • Supabase or isolated memory)]
  N -->|conflict or sensitive| H[Human review]
  D -->|qualify revision| L[LangGraph] --> E[Gemini • structured facts]
  E --> V[Validate evidence] --> S[Deterministic score and confidence]
  S --> P[Policy • consent and routing]
  P --> H
  P --> Q[Persist decision and queued actions]
  Q --> D
  Q --> W[Worker • automatic in sandbox or manual]
  W --> C[Calendar • simulated or Google Meet]
  W --> M[Simulated messaging]
  W --> T[Audit events and error queue] --> D
```

## Qualification and action execution

[Open SVG](workflow.svg)

```mermaid
flowchart TD
  A[Load conversation revision] -->|cached| B[Return saved run]
  A -->|new| C{Consent and safety}
  C -->|stop| X[Suppress outreach]
  C -->|risk or conflict| H[Human review]
  C -->|eligible| E[Extract facts with Gemini]
  E --> V{Schema and quotes valid?}
  V -->|retryable • up to 3 attempts| E
  V -->|invalid after repair| H
  E -->|terminal provider failure| F[Error queue and review]
  V -->|yes| S[Compute gaps • score • confidence]
  S --> R{Route}
  R -->|risk or uncertainty| H
  R -->|opt-out| X
  R -->|missing| K[Ask up to two questions]
  R -->|Hot| O[Offer slots]
  R -->|Warm| U[Follow up with consent]
  R -->|Cold| P[Park or permitted nurture]
  K & O & U & P & H & X & F --> J[Persist once • plan eligible actions]
  J -->|due job| W[Claim lease and recheck policy]
  W -->|clarification reply| A
  W -->|silent for 72 hours| Z[Park with provisional audit grade]
  W -->|confirmed slot| T[Recheck availability and reconcile booking]
  W -->|delivery| M[Simulated outbox]
  W -->|retry exhausted| F2[Record failure for operator]
```

## PostgreSQL relationships

[Open SVG](database.svg)

```mermaid
erDiagram
  leads ||--o{ lead_identities : owns
  leads ||--o{ webhook_events : receives
  leads ||--o{ messages : contains
  webhook_events ||--o| messages : supplies
  leads ||--o{ activity_logs : records
  webhook_events o|--o{ activity_logs : explains
  leads ||--o{ human_reviews : requires
  webhook_events ||--o| human_reviews : triggers
  leads ||--o{ qualification_runs : versions
  leads ||--o{ follow_ups : schedules
  leads ||--o{ meetings : retains
  leads o|--o{ error_queue : identifies
  leads ||--o{ action_events : audits
  follow_ups o|--o{ action_events : generates
```

## Deployment and trust boundaries

[Open SVG](trust.svg)

```mermaid
flowchart TD
  subgraph Browser
    R[React • masked contacts and operator-visible text]
  end
  subgraph Local_host
    G[Loopback gateway • session and origin checks]
    B[FastAPI • graph and action worker]
    S[Ignored .env and secrets directory]
    I[(Sandbox memory)]
    G --> B
    S -->|keys • CA • OAuth| B
    B --> I
  end
  R <-->|same origin • HttpOnly cookie| G
  subgraph External_services
    D[(Supabase • restricted role and RLS)]
    L[Gemini • extraction and copy selection]
    C[Google Calendar • dedicated calendar]
  end
  B -->|persistent only • verified TLS| D
  B -->|HTTPS • limited context| L
  B -->|approved mode • OAuth| C
```

The workflow combines graph decisions and later worker outcomes. A lead reply enters intake as a new revision. A confirmed selection schedules a separate booking job. The database diagram shows foreign keys across migrations 001–004. Composite keys also enforce matching lead and webhook provenance. A job can refer to meeting details through payload data without a direct foreign key. See [database controls](database.md) and [worker recovery](actions.md).
