BEGIN;
-- One immutable decision per lead conversation snapshot. Existing rows can remain null.
ALTER TABLE leadpilot.qualification_runs
    ADD COLUMN revision text CHECK (revision ~ '^[a-f0-9]{64}$'),
    ADD CONSTRAINT qualification_snapshot UNIQUE (lead_id, revision);
GRANT SELECT, INSERT ON leadpilot.qualification_runs TO leadpilot_backend;
GRANT INSERT ON leadpilot.error_queue TO leadpilot_backend;
COMMIT;
