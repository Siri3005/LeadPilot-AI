import json
import os
from dataclasses import dataclass
from typing import Protocol

from app.core.config import ROOT
from app.schemas.qualification import Extraction


@dataclass
class Reply:
    text: str
    model: str
    tokens: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None


class Temporary(Exception):
    pass


class ProviderFailure(Exception):
    pass


class Provider(Protocol):
    model: str

    def generate(self, context: dict, version: str, repair: bool) -> Reply: ...


def prompt(context: dict, version: str, repair: bool) -> tuple[str, str]:
    if version not in {"v1", "v2"}:
        raise ValueError("Unsupported prompt")
    base = ROOT / "prompts" / version
    system = (base / "system.txt").read_text(encoding="utf8")
    if repair:
        system += ("\nRepair the extraction. Use exact quotes, valid types and consistent bounds."
                   " Provide a separate evidence entry for EVERY populated field."
                   " Omit all facts without matching evidence. Use only supported currencies.")
    user = (base / "user.txt").read_text(encoding="utf8")
    return system, user.replace("{context}", json.dumps(context, ensure_ascii=False))


class Gemini:
    def __init__(self) -> None:
        self.model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

    def generate(self, context: dict, version: str, repair: bool) -> Reply:
        from google import genai
        from google.genai import types

        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise ProviderFailure
        system, user = prompt(context, version, repair)
        try:
            options = types.HttpOptions(timeout=30000, retry_options=types.HttpRetryOptions(attempts=1))
            with genai.Client(api_key=key, http_options=options, vertexai=False) as client:
                response = client.models.generate_content(
                    model=self.model, contents=user,
                    config=types.GenerateContentConfig(
                        system_instruction=system, response_mime_type="application/json",
                        response_json_schema=Extraction.model_json_schema(), max_output_tokens=4096,
                    ))
            usage = response.usage_metadata
            return Reply(response.text or "", response.model_version or self.model,
                         getattr(usage, "total_token_count", None),
                         getattr(usage, "prompt_token_count", None),
                         getattr(usage, "candidates_token_count", None))
        except Exception as exc:
            if (getattr(exc, "code", None) in {408, 429, 500, 502, 503, 504}
                    or isinstance(exc, (TimeoutError, ConnectionError))
                    or type(exc).__name__ in {"ReadTimeout", "ConnectTimeout", "ConnectError", "RemoteProtocolError"}):
                raise Temporary from None
            raise ProviderFailure from None


class MockProvider:
    """Explicit fixture injection only. Never selected by the web server."""
    model = "mock"

    def __init__(self, *responses: str | Exception) -> None:
        self.responses = responses
        self.calls = 0

    def generate(self, context: dict, version: str, repair: bool) -> Reply:
        current = self.responses[min(self.calls, len(self.responses)-1)]
        self.calls += 1
        if isinstance(current, Exception):
            raise current
        return Reply(current, self.model)
