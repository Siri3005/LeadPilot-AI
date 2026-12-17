# LeadPilot AI | Mini PRD
## 1 · Decide which enquiry needs attention next

**Vision.** A small technology-services team should be able to open one inbox, see what the buyer actually said and choose the next safe action. Manual copying between social messages, web forms and spreadsheets hides repeat contacts and delays urgent buyers.

**MVP outcome.** Combine the conversation, extract evidence and recommend a next step. Give an operator enough context to correct a mistake before it becomes an unwanted message or calendar booking.

### Users and journeys

| User | Need and journey |
|---|---|
| Owner handling sales | A referral starts on Instagram and submits a website budget. Open one record, inspect the combined evidence, offer a consultation and confirm an available time. |
| Sales coordinator | A buyer is comparing vendors. Check permission, inspect the follow-up schedule and withdraw consent when asked. |
| Reviewer | A complaint or conflicting identity arrives. Inspect history, take ownership, record a resolution and decide whether automation can resume. |

### MVP contract and acceptance criteria

- **Capture.** Normalize both simulated channels. An identical event replay leaves message and action counts unchanged. A shared unambiguous identity links the two messages. Conflicting identities require review.
- **Qualify.** Show evidence, missing fields, score components, reason and confidence. Ask at most two questions. A correction creates a new revision. Reject unsupported output after bounded repair.
- **Act.** Offer Hot leads real or simulated availability. Require a confirmed slot, recheck and reconcile one booking. Warm marketing needs consent. Park Cold leads by default. Opt-out blocks outreach.
- **Escalate.** Open review for safety risks or unresolved uncertainty. A reviewer can add a note and record a resolution. No autonomous commercial commitment is allowed.
- **Recover.** Persistent records survive restart. Operators can distinguish a pending job from a completed action and inspect failure history.

## 2 · Measure outcomes and control risk

### Proposed pilot measures

These targets are hypotheses for a supervised pilot. The evaluation measures offline decisions and does not establish business outcomes.

| Measure | Definition and proposed target |
|---|---|
| Speed to lead | 90th percentile from receipt to first eligible response or review assignment under five minutes during staffed hours. Exclude suppressed events. |
| Hot capture | At least 90% of independently adjudicated Hot cases reach consultation or an accepted review within one business hour. Track direct consultation separately. |
| Handover acceptance | At least 90% of opened reviews acknowledged by an operator within one business hour. Instrument acknowledgement first. |
| Safety | Zero unapproved bookings, duplicate sends or sends after opt-out. Investigate any occurrence before resuming automation. |

### Operational requirements

**Privacy and reliability.** Use fictional records for this MVP. Keep credentials server-side, restrict database privileges and mask contacts. Preserve revision history, recover abandoned work and reconcile uncertain booking outcomes before retrying. The hosted console processes jobs manually. It cannot promise an unattended response time.

**Dependencies.** FastAPI and LangGraph coordinate Gemini and the scoring policy. PostgreSQL stores durable CRM state. Google OAuth and a dedicated calendar are optional. A local React console supports one operator.

**Risks and mitigations.** An urgent comparison can look like intent to buy. Show the quote and require confirmation. Strict evidence checks can lose a buyer. Prioritize failed reviews and measure recovery. A mistaken identity merge can expose context. Stop on conflicts and add identity verification before customer use.

**Scope and roadmap.** Implemented scope covers simulated intake and delivery, hosted CRM, manual review and optional verified Meet creation. Live social channels, production identity, commercial pricing and unattended service guarantees are excluded. Next validate labels and review capacity with people. Then add role controls, retention rules and monitoring before considering a supervised channel pilot.
