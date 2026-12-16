"""Constrained copy selection. Only approved fragments enter the outbound body."""

import json
import os
import re
from time import monotonic
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict

from app.core.config import ROOT
from app.guardrails.intake import RISK, redact
from app.models.actions import Action, Event, Permanent, Retryable
from app.models.domain import Message
from app.repositories.store import Session
from app.schemas.qualification import Run

SERVICES = {
    "website": "website",
    "web development": "website",
    "crm": "CRM",
    "mobile app": "mobile app",
    "ecommerce": "online store",
    "e-commerce": "online store",
    "chatbot": "chatbot",
    "automation": "automation",
    "seo": "SEO",
    "app development": "app",
    "web design": "web design",
}
QUESTIONS = {
    "scope": "What would you like to prioritise first?",
    "example": "Would it help to discuss an example of what you have in mind?",
    "next": "Would you like to discuss the next steps?",
}


class Choice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: Literal["scope", "example", "next"]
    greeting: Literal["Hello", "Hi", "Namaste"]


class Writer(Protocol):
    def compose(self, run: Run, messages: list[Message], step: int) -> tuple[str, dict]: ...


def render(choice: Choice, run: Run, step: int) -> str:
    service = SERVICES.get((run.data.facts.service_requirement or "").strip().casefold())
    if not service:
        raise Permanent
    opening = "Following up on" if step == 1 else "One last check about"
    return f"{choice.greeting}! {opening} your {service} enquiry. {QUESTIONS[choice.question]}"


class GeminiWriter:
    def compose(self, run, messages, step):
        from google import genai
        from google.genai import types

        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise Permanent
        model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
        started = monotonic()
        data = {
            "service": run.data.facts.service_requirement,
            "missing": run.data.missing,
            "step": step,
            "intent": run.data.facts.intent,
            "messages": [redact(m.content, m.contact.name)[:500] for m in messages[-3:]],
        }
        system = (ROOT / "prompts/follow_up/v1.txt").read_text(encoding="utf8")
        try:
            options = types.HttpOptions(
                timeout=20000, retry_options=types.HttpRetryOptions(attempts=1)
            )
            with genai.Client(api_key=key, vertexai=False, http_options=options) as client:
                reply = client.models.generate_content(
                    model=model,
                    contents=json.dumps(data),
                    config=types.GenerateContentConfig(
                        system_instruction=system,
                        response_json_schema=Choice.model_json_schema(),
                        response_mime_type="application/json",
                    ),
                )
            choice = Choice.model_validate_json(reply.text)
        except Exception as exc:
            if getattr(exc, "code", None) in (400, 401, 403, 404):
                raise Permanent from None
            raise Retryable from None
        return render(choice, run, step), dict(
            model=reply.model_version or model,
            prompt="follow_up/v1",
            tokens=getattr(reply.usage_metadata, "total_token_count", None),
            latency_ms=round((monotonic() - started) * 1000),
        )


class Communication(Protocol):
    def deliver(self, tx: Session, action: Action, body: str, telemetry: dict) -> None: ...


class SimulatedChat:
    def __init__(self, channel: Literal["instagram", "website"]):
        self.channel = channel

    def deliver(self, tx, action, body, telemetry):
        if (
            not body.strip()
            or len(body) > 800
            or RISK.search(body)
            or re.search(
                r"https?://|www\.|[$₹€£]|\b(price|free|offer guaranteed|INR|USD|promise|deliver by)\b",
                body,
                re.I,
            )
        ):
            raise Permanent
        tx.add(
            Event(
                lead_id=action.lead_id,
                action_id=action.id,
                correlation_id=action.id,
                event="delivered",
                details=dict(
                    channel=self.channel,
                    body=body,
                    delivery_status="simulated",
                    revision=action.revision,
                    **telemetry,
                ),
            )
        )


def send(tx: Session, a: Action, body: str, telemetry: dict | None = None) -> None:
    channel = tx.find(Message, lead_id=a.lead_id)[-1].source.value
    SimulatedChat(channel).deliver(tx, a, body, telemetry or {})
