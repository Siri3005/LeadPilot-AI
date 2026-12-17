# Calendar and Google Meet setup

Default CALENDAR_PROVIDER=simulated. This mode never authenticates with Google and returns no Meet link. Switching to google requires a dedicated secondary calendar owned by the test account. Missing credentials fail closed.

1. In [Google Cloud Console](https://console.cloud.google.com/) select a test project, enable Google Calendar API and configure the OAuth consent screen. Add the test account as a test user if required.
2. Create a Desktop app OAuth client. Store the downloaded client JSON only at secrets/google-client.json. In Google Calendar create an empty secondary test calendar owned by that user. Save its Calendar ID alone in secrets/calendar-id.txt. Primary calendars are rejected.
3. From the repository root run `.\.venv\Scripts\python.exe scripts/calendar_oauth.py` for the loopback consent flow. It stores the refreshable credential in secrets/google-token.json. The [requested scopes](https://developers.google.com/workspace/calendar/api/auth) cover availability and events on owned calendars. The OAuth grant can cover other owned calendars, so isolate the test account. Only the configured secondary ID is used.
4. Set CALENDAR_PROVIDER=google only when ready. Verify availability first. Before the first event obtain explicit approval and then set GOOGLE_EVENT_APPROVED=yes privately for that test process. Keep automatic workers stopped during the smoke check.
5. For an isolated provider-only test with its own approval, run `.\.venv\Scripts\python.exe scripts/calendar_smoke.py --approved-test-event`. It proposes a free time and requires CONFIRM. It rechecks availability and uses a persistent local test ID to reconcile retries. No attendees or invitations. The script retains the test event. It checks the provider response for a real hangoutLink without printing it. Reset the approval setting afterwards.

The provider requests a [new conference](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert) using conferenceDataVersion=1. If Meet is unsupported or delayed, do not claim success. Inspect the provider calendar privately. The normal worker persists returned conference status and never fabricates a link. Do not share credentials, token files, calendar IDs or invitation links.

## Phase 4.5 end-to-end verification

On December 17, 2026, OAuth and free/busy passed for the dedicated secondary calendar. Before writing, a read-only search found no overlapping event or prior Google booking attempt for the approved 10:30–11:00 IST slot. The app offered real availability, recorded explicit confirmation, rechecked free/busy, then inserted one synthetic event. Google returned a Meet URL, verified by reading the tagged event back and matching the stored link in Supabase. No meeting was joined. Google received no attendees and updates were disabled.

The scoped verifier scripts/verify_google_booking.py takes --approved-slot-and-cancel with a timezone-aware ISO timestamp and requires process-only write approval. It uses a synthetic website enquiry and deterministic extraction, real CRM and Google providers, and simulated chat. Use only with explicit authorization to create and cancel the selected event. It is distinct from calendar_smoke.py, which would create a separate event. Preserve secrets/google-workflow.json for recovery. It binds retries to the same synthetic conversation and slot. Do not reset that file to bypass replay protection.

Confirmation and booking replays returned the original job. Google readback checked the provider ID, private marker, exact time and absence of attendees. A fresh database connection found one meeting. Cancellation targeted only the tagged event. An independent check verified its absence from active events and a cancelled CRM record. The audit retained the conference reference, three completed actions, 21 action events, six lead activities and two simulated delivery records. No external timeout was induced. Ambiguous writes are covered by simulated recovery tests.

Read-only recheck from the repository root with the original local configuration:

```powershell
.\.venv\Scripts\python.exe scripts/audit_google_booking.py
```

Keep access tokens, refresh tokens, OAuth JSON, calendar identifiers and test state under the ignored secrets directory. No credential or conference URL is required in a report. Reauthorize only if access expires or is revoked. Grant new write approval for any further real event.
