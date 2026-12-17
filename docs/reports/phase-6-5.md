# Phase 6.5 verification | 17 December 2026

## Hosted CRM and restart

The operator console opened 10 existing leads using the restricted Supabase connection with TLS. Three synthetic identities brought the total to 13. Persistent mode ran with manual job execution and no background poller. No migrations were applied.

- Instagram and website enquiries with the same synthetic email produced one lead, `63c30d1b-c1a3-4996-a1b5-4017c23070d4`, with two messages. Live Gemini 3.1 Flash Lite with prompt v2 took two attempts (21,951 ms). Deterministic scoring returned 90/100, Hot, routed to consultation.
- After stopping the server, starting a fresh process and signing in again, the inbox returned the same ID, messages, qualification, score, route and seven activity entries. Replaying the original Instagram webhook returned a duplicate response. Counts stayed at two messages, one qualification and seven entries.
- A separate Warm lead scored 60. Two consent-based follow-ups remain scheduled. A synthetic injection attempt went to one open human review without model execution. No customer messages were sent.

The [before](../screenshots/persistent-before.png) and [after](../screenshots/persistent-after.png) views intentionally show the same stored result before calendar processing. The captures use synthetic data. Score labels now use component names because PostgreSQL can return JSON keys in a different order.

## Dedicated Google test calendar

Google availability returned three slots. The operator authorized only 15:00-15:30 IST on 17 December. The console confirmed that slot and processed one booking. A direct provider lookup matched the tagged event ID, start and Google Meet URL stored in Supabase and confirmed no attendees. No invitations were sent. Replaying confirmation left one booking action and one meeting.

After verification the console cancelled only that event. Google returned no active event for its ID. Supabase retained one cancelled meeting and a parked lead. All three jobs completed. The 21 action audit entries include offer processing, customer confirmation, meeting confirmation and cancellation. No Meet call was joined. This approval is spent.

## Regression and boundaries

- Backend with isolated local PostgreSQL passed 100 tests with two optional skips. Offline evaluation passed 15 tests. The full live benchmark was not repeated.
- Five Edge Playwright scenarios passed across desktop and mobile using fixtures and simulated calendar operations. The hosted checks above were separate. Frontend lint, TypeScript, Vite build, Ruff and Python dependency checks passed.
- The local operator uses a masked passphrase, throttling, expiry, session rotation, logout and exact origin checks. Browser input cannot enable Google. See [launch and provider controls](../architecture/console.md).
- Production identity management, multi-user roles and large-dataset pagination remain future work. Scheduled actions do not establish delivery. Calendar and messaging simulation remain the default.
