from fastapi import FastAPI

app = FastAPI(title="LeadPilot AI")


@app.get("/health")
def health_check() -> dict[str, str]:
    """Report process liveness independently of external services."""
    return {"status": "ok"}
