-- Initial setup only, after approved 001_intake.sql. No password in SQL history.
BEGIN;
CREATE ROLE leadpilot_app LOGIN INHERIT NOCREATEDB NOCREATEROLE;
GRANT leadpilot_backend TO leadpilot_app;
COMMIT;
-- Set the password separately with psql's interactive password command.
