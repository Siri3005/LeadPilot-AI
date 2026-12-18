# Render evaluator sandbox

Deploy the repository root Dockerfile as one Free web service with automatic deploys off and HTTP health path `/healthz`. Keep the default Render hostname. The runtime reads `RENDER_EXTERNAL_HOSTNAME` and `PORT` from Render. Add only a Render secret file named `demo-passphrase` containing at least 32 random characters. Rotate it and restart after review. Share access privately.

The React build and FastAPI console share one HTTPS origin. The server checks the exact host and write origin, uses a two-hour Secure HttpOnly SameSite Strict cookie and accepts one operator session at a time. Six failed logins per minute and 30 authenticated API writes per minute are shared service limits. Use synthetic data only. All operators see the same in-memory state. Restarting or spinning down resets changes and sessions.

Twenty examples use archived extraction results and the Evaluation Lab reads the existing 60-case report. New enquiries support intake only. Follow-ups use approved templates and simulated delivery. Calendar actions are simulated. Never attach a database, provider keys, OAuth files, environment groups or persistent disks. Verify unauthenticated workspace rejection, sign-in, sandbox indicators, evaluation data and logout after deployment. Free instances can take about a minute to wake after 15 minutes idle.
