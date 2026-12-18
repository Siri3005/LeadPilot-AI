# Render evaluator sandbox

Deploy the repository root Dockerfile as one Free web service with automatic deploys off and HTTP health path `/healthz`. Keep the default Render hostname. The runtime reads `RENDER_EXTERNAL_HOSTNAME` and `PORT` from Render. Add only a Render secret file named `demo-passphrase` containing at least 32 random characters. Rotate it and restart after review. Share access privately.

The Render build offers Explore Live Demo without a password. Each visitor gets a fresh copy of the initial synthetic records, a separate simulated calendar and a 20-minute session. Signing out discards that copy. The passphrase still protects a separate two-hour operator session. Restarting or spinning down resets all changes and sessions.

The React build and FastAPI console share one HTTPS origin. The server checks the exact host and write origin and sets Secure HttpOnly SameSite Strict cookies. The Free service allows 12 concurrent visitors, six demo starts and six failed operator logins per minute, and 30 API writes per minute across sessions. Use synthetic data only.

Twenty examples use archived extraction results and the Evaluation Lab reads the existing 60-case report. New enquiries support intake only. Follow-ups use approved templates and simulated delivery. Calendar actions are simulated. Never attach a database, provider keys, OAuth files, environment groups or persistent disks. Verify unauthenticated workspace rejection, sign-in, sandbox indicators, evaluation data and logout after deployment. Free instances can take about a minute to wake after 15 minutes idle.
