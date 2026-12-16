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
