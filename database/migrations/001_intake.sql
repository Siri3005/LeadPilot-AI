BEGIN;
CREATE SCHEMA leadpilot;
REVOKE ALL ON SCHEMA leadpilot FROM PUBLIC;
CREATE ROLE leadpilot_backend NOLOGIN;
GRANT USAGE ON SCHEMA leadpilot TO leadpilot_backend;
SET LOCAL search_path = leadpilot, pg_catalog;

CREATE TYPE lead_status AS ENUM (
  'NEW','QUALIFYING','AWAITING_CLARIFICATION','SCORED','FOLLOW_UP_SENT',
  'BOOKING_PENDING','MEETING_BOOKED','PARKED','HUMAN_REVIEW','HANDED_OVER','CLOSED','OPTED_OUT'
);
CREATE TYPE channel AS ENUM ('instagram','website');

CREATE TABLE leads (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  contact jsonb NOT NULL CHECK (jsonb_typeof(contact)='object'),
  owner uuid,
  status lead_status NOT NULL DEFAULT 'NEW',
  opted_out_at timestamptz,
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK ((status='OPTED_OUT') = (opted_out_at IS NOT NULL))
);
CREATE INDEX lead_status_idx ON leads(status, created_at);
CREATE INDEX lead_order_idx ON leads(created_at,id);

CREATE TABLE lead_identities (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  kind text NOT NULL CHECK (kind IN ('email','phone','instagram','website')),
  value text NOT NULL CHECK (btrim(value)<>''),
  UNIQUE(kind,value)
);

CREATE TABLE webhook_events (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  source channel NOT NULL,
  event_id varchar(160) NOT NULL CHECK (btrim(event_id)<>''),
  correlation_id uuid NOT NULL UNIQUE,
  fingerprint text NOT NULL CHECK (fingerprint ~ '^[a-f0-9]{64}$'),
  outcome text NOT NULL CHECK (outcome IN ('created','linked','review')),
  UNIQUE(source,event_id),
  UNIQUE(id,lead_id,source),
  UNIQUE(id,lead_id,correlation_id),
  UNIQUE(id,lead_id)
);

CREATE TABLE messages (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  webhook_id uuid NOT NULL UNIQUE,
  source channel NOT NULL,
  external_id varchar(160),
  contact jsonb NOT NULL CHECK (jsonb_typeof(contact)='object'),
  content text NOT NULL CHECK (length(content) BETWEEN 1 AND 8000),
  sent_at timestamptz,
  opt_out boolean NOT NULL DEFAULT false,
  FOREIGN KEY(webhook_id,lead_id,source) REFERENCES webhook_events(id,lead_id,source)
);

CREATE TABLE activity_logs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  webhook_id uuid,
  correlation_id uuid NOT NULL,
  action text NOT NULL CHECK (action IN ('enquiry_received','status_changed')),
  previous_status lead_status,
  new_status lead_status NOT NULL,
  outcome text NOT NULL CHECK (outcome IN ('created','linked','review','success')),
  FOREIGN KEY(webhook_id,lead_id,correlation_id) REFERENCES webhook_events(id,lead_id,correlation_id),
  CHECK (action <> 'status_changed' OR (previous_status IS NOT NULL AND previous_status <> new_status))
);
CREATE INDEX activity_event_idx ON activity_logs(webhook_id);

CREATE TABLE human_reviews (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  webhook_id uuid NOT NULL UNIQUE,
  candidates jsonb NOT NULL CHECK (jsonb_typeof(candidates)='array'),
  reason text NOT NULL,
  owner uuid,
  status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','resolved')),
  FOREIGN KEY(webhook_id,lead_id) REFERENCES webhook_events(id,lead_id)
);

CREATE TABLE qualification_runs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  data jsonb NOT NULL CHECK (jsonb_typeof(data)='object'),
  confidence numeric CHECK (confidence BETWEEN 0 AND 1),
  score jsonb CHECK (score ? 'grade' AND score->>'grade' IN ('HOT','WARM','COLD'))
);
CREATE TABLE follow_ups (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  due_at timestamptz NOT NULL,
  status text NOT NULL CHECK (status IN ('pending','sent','cancelled'))
);
CREATE INDEX pending_due_idx ON follow_ups(due_at) WHERE status='pending';
CREATE TABLE meetings (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid NOT NULL REFERENCES leads(id),
  starts_at timestamptz NOT NULL,
  status text NOT NULL CHECK (status IN ('pending','booked','cancelled'))
);
CREATE TABLE error_queue (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  created_at timestamptz NOT NULL DEFAULT now(),
  lead_id uuid REFERENCES leads(id),
  correlation_id uuid NOT NULL,
  code text NOT NULL,
  attempts integer NOT NULL DEFAULT 0 CHECK (attempts>=0),
  retry_at timestamptz
);

DO $$
DECLARE
  relation_name text;
BEGIN
  FOREACH relation_name IN ARRAY ARRAY[
    'leads','lead_identities','webhook_events','messages','activity_logs',
    'human_reviews','qualification_runs','follow_ups','meetings','error_queue'
  ] LOOP
    EXECUTE format('ALTER TABLE leadpilot.%I ENABLE ROW LEVEL SECURITY', relation_name);
    EXECUTE format('REVOKE ALL ON leadpilot.%I FROM PUBLIC', relation_name);
    EXECUTE format('CREATE POLICY backend_only ON leadpilot.%I TO leadpilot_backend USING (true) WITH CHECK (true)', relation_name);
    IF relation_name <> 'leads' THEN
      EXECUTE format('CREATE INDEX ON leadpilot.%I (lead_id,created_at,id)', relation_name);
    END IF;
  END LOOP;
END $$;

GRANT SELECT, INSERT ON leads,lead_identities,webhook_events,messages,activity_logs,human_reviews TO leadpilot_backend;
GRANT UPDATE(contact,status,opted_out_at,updated_at) ON leads TO leadpilot_backend;
COMMIT;
