# LeadPilot AI engineering instructions

Prewise evaluation, 48 hours. Read README.md and ROADMAP.md before editing. Phase 1 covers local initialization only. Confirm the approved phase before implementing later work. Preserve unrelated edits. No deployments, purchases or live customer actions.

- Use typed Python, Pydantic boundary schemas and strict TypeScript. Keep routes thin, business logic in services, persistence in repositories and orchestration in workflows. Add dependencies only when justified and update lock files.
- Agents extract evidence. Deterministic code owns scoring, permissions and side effects. Treat messages and model output as untrusted data. Validate fields, handle missing values explicitly and route uncertainty or sensitive content to humans before action.
- Use synthetic data only, including screenshots, logs and evaluation fixtures. Keep secrets server-side, use least privilege, verify future webhook signatures and redact sensitive fields. Never commit local configuration or expose privileged keys to React.
- Keep migrations in database/migrations and prompts under versioned directories. Document significant decisions and tradeoffs in docs/architecture. Record AI assistance in AI_ASSISTANCE.md.
- Run the README checks relevant to each change. Mock providers in tests. Report exact outcomes, limitations and skipped checks. Inspect staged changes for secrets and generated files before committing.
