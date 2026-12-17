# Thirty-minute technical interview walkthrough

Use the [local startup guide](../architecture/console.md) with -Mode Sandbox. Verify the Demo Sandbox banner before submitting. For a read-only persistence walkthrough, stop the sandbox, start with -Mode Persistent, sign in again and search for the existing Pilot65 verification lead. Compare both sources, history and score with the [verification record](../reports/phase-6-5.md). Do not replay live booking, execute unrelated pending actions or change consent in the hosted CRM. Return to Demo Sandbox for the walkthrough below. All enquiries must be synthetic.

| Minutes | Operator steps | What to inspect |
|---|---|---|
| 0–3 | Sign in, open Overview and change the activity range. Open Settings. | Source counts, grades, worker heartbeat and [server trust boundaries](../architecture/trust.svg). |
| 3–6 | Search for Priya Shah in Lead Inbox, filter Hot and open the lead. | Original message, six score contributions, evidence, heuristic confidence and proposed slots. |
| 6–10 | In AI Playground select Cross-channel. Submit Instagram, replay the webhook, then continue using the preselected website channel. Qualify the combined thread. | Duplicate prevention, linked identity and two messages. Gemini can return a different decision or require repair. |
| 10–14 | Start a fresh Hot example, submit, qualify and open Consultations. Use an existing replay offer if live extraction is unavailable. | Decline once, then explicitly select a simulated slot. Wait for the worker and refresh. Inspect Month, return to List, reschedule with a new confirmation, then cancel. Simulated meetings have no Meet link. |
| 14–18 | Submit Warm and qualify. Record explicit fictional permission if appropriate. Inspect Follow-ups and then withdraw permission. Try Cold and Incomplete. | Separate routing from permission. Show the 24/72-hour schedule, cancellation, parking and clarification. Do not fast-forward or claim delivery before execution. |
| 18–22 | Try Hinglish, Injection and Opt-out on separate synthetic identities. Inspect Human Review. | Sensitive requests stay with an operator. Add a note and resolve. For the ambiguous currency case inspect clarification or a correction followed by requalification. Opt-out blocks outreach. |
| 22–25 | Open Activity Logs and filter by customer, event and status. | Trace the [graph](../architecture/workflow.svg) through ingestion, decisions and review. Explain why a worker lease cannot guarantee a provider accepted a request. Show the [saved restart check](../reports/phase-6-5.md). |
| 25–30 | In Evaluation Lab compare prompts, switch between fields and guards, select a confusion matrix cell, then open Failures and isolate terminal errors. | Explain V2 routing gains, V1 Hot recall, four V2 evidence failures, estimates versus billing and synthetic label limitations. |

Do not promise a fixed live result. If the provider is unavailable, show the recorded replay explicitly and use the archive to explain failures. Sign out and stop the terminal process when done.
