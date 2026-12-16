"""Explicitly opted-in, synthetic, no database writes."""
import os
import pytest

from app.agents.extraction import Gemini
from app.core.config import load_local_config
from app.schemas.qualification import Extraction


@pytest.mark.skipif(os.getenv("LIVE_GEMINI") != "1", reason="Live Gemini opt-in required")
def test_live_gemini():
    load_local_config()
    if not os.getenv("GEMINI_API_KEY"):
        pytest.skip("No Gemini credential")
    message = "I need a website. Budget INR 80000. I want to buy this month."
    response = Gemini().generate({"messages": [message]}, "v2", False)
    result = Extraction.model_validate_json(response.text, strict=True)
    assert result.facts.service_requirement
    assert 80000 in (result.facts.budget_min, result.facts.budget_max)
    assert all(e.quote in message for e in result.evidence)
    print("Model", response.model, "total tokens", response.tokens)


@pytest.mark.skipif(os.getenv("LIVE_GEMINI") != "1", reason="Live Gemini opt-in required")
def test_live_graph_evidence():
    """Exercise production validation and bounded repairs separately from one-shot extraction."""
    from app.repositories.store import MemoryRepository
    from app.schemas.intake import Website
    from app.services.intake import ingest
    from app.workflows.qualification import qualify

    load_local_config()
    if not os.getenv("GEMINI_API_KEY"):
        pytest.skip("No Gemini credential")
    repo = MemoryRepository()
    text = "I need a website. Budget INR 80000. I want to buy this month."
    lead = ingest(repo, Website(submission_id="live-check", message=text).enquiry()).lead_id
    run = qualify(repo, lead, Gemini())
    print("Validated workflow attempts", run.data.attempts, "route", run.data.route)
    assert run.data.facts.service_requirement
    assert 80000 in (run.data.facts.budget_min, run.data.facts.budget_max)
    assert run.data.evidence and all(item.quote in text for item in run.data.evidence)
    assert 1 <= run.data.attempts <= 3
