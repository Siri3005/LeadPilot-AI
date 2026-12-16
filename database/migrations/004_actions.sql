BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL search_path = leadpilot, pg_catalog;

-- Keep the original follow-up delivery summary and add a detailed execution state.
ALTER TABLE follow_ups
  ADD COLUMN action_key text UNIQUE,
  ADD COLUMN kind text CHECK (kind IN ('offer','book','cancel','move','follow_up','nurture','clarify','park')),
  ADD COLUMN state text CHECK (state IN ('proposed','scheduled','processing','awaiting_confirmation',
      'completed','failed','cancelled','unknown')),
  ADD COLUMN revision text,
  ADD COLUMN attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
  ADD COLUMN lease_until timestamptz,
  ADD COLUMN payload jsonb NOT NULL DEFAULT '{}' CHECK (jsonb_typeof(payload)='object');
CREATE INDEX action_due ON follow_ups(state,due_at,lease_until);
ALTER TABLE meetings ADD COLUMN details jsonb NOT NULL DEFAULT '{}' CHECK (jsonb_typeof(details)='object');
CREATE UNIQUE INDEX meeting_provider_ref ON meetings ((details->>'provider'),(details->>'event_id'));
CREATE UNIQUE INDEX active_lead_meeting ON meetings(lead_id) WHERE status='booked';
CREATE UNIQUE INDEX active_slot ON meetings(starts_at) WHERE status='booked';

CREATE TABLE action_events (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  action_id uuid REFERENCES follow_ups(id),
  correlation_id uuid NOT NULL,
  event text NOT NULL CHECK (event <> ''),
  details jsonb NOT NULL DEFAULT '{}' CHECK (jsonb_typeof(details)='object')
);
CREATE INDEX action_history ON action_events(lead_id,created_at,id);
CREATE UNIQUE INDEX simulated_delivery_once ON action_events(action_id) WHERE event='delivered';
ALTER TABLE action_events ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON action_events FROM PUBLIC;
CREATE POLICY backend_only ON action_events TO leadpilot_backend USING (true) WITH CHECK (true);
GRANT SELECT,INSERT ON follow_ups,meetings,action_events TO leadpilot_backend;
GRANT UPDATE(status,state,due_at,attempts,lease_until,payload) ON follow_ups TO leadpilot_backend;
GRANT UPDATE(status,starts_at,details) ON meetings TO leadpilot_backend;
GRANT UPDATE(status,owner) ON human_reviews TO leadpilot_backend;
COMMIT;
