from typing import Literal

from pydantic import Field, model_validator

from app.models.domain import Model, Qualification, Related

FieldName = Literal["name", "company", "location", "email", "phone", "service_requirement",
                    "requirements", "budget_min", "budget_max", "currency", "timeline",
                    "urgency", "decision_authority", "intent", "consultation"]


class Evidence(Model):
    field: FieldName
    quote: str = Field(min_length=1, max_length=300)
    basis: Literal["explicit", "interpreted"]


class Facts(Qualification):
    requirements: str | None = None
    urgency: Literal["urgent", "flexible", "normal"] | None = None
    intent: Literal["buy", "explore", "low"] | None = None
    consultation: bool | None = None


class Extraction(Model):
    facts: Facts
    evidence: list[Evidence]
    ambiguous: list[FieldName]
    conflicts: list[FieldName]
    updated: list[FieldName]
    risks: list[Literal["injection", "sensitive", "discount", "commitment", "opt_out"]]

    @model_validator(mode="after")
    def validate_support(self) -> "Extraction":
        facts = self.facts.model_dump(exclude_none=True)
        facts.pop("missing_critical_fields", None)
        if self.facts.currency and self.facts.currency not in {
            "INR", "USD", "GBP", "EUR", "AED", "CAD", "AUD", "SGD", "JPY"
        }:
            raise ValueError("Unsupported currency")
        if any(isinstance(v, str) and not v.strip() for v in facts.values()):
            raise ValueError("Blank fact")
        supported = {e.field for e in self.evidence}
        # A single fixed amount can legitimately support both identical bounds.
        if self.facts.budget_min is not None and self.facts.budget_min == self.facts.budget_max:
            for item in self.evidence:
                if item.field in {"budget_min", "budget_max"}:
                    other = "budget_max" if item.field == "budget_min" else "budget_min"
                    if other not in supported:
                        self.evidence.append(item.model_copy(update={"field": other}))
                        supported.add(other)
                    break
        if set(facts) != supported or not set(self.updated) <= set(facts):
            raise ValueError("Every fact needs evidence")
        return self


class Breakdown(Model):
    points: int
    reason: str


class Score(Model):
    points: int = Field(ge=0, le=100)
    grade: Literal["HOT", "WARM", "COLD"] | None
    breakdown: dict[str, Breakdown]
    reason: str


class Decision(Model):
    facts: Facts
    evidence: list[Evidence] = []
    conflicts: list[str] = []
    ambiguous: list[str] = []
    updated: list[str] = []
    missing: list[str] = []
    route: Literal["consultation", "follow_up", "park", "clarify", "review", "suppress", "error"]
    reason: str
    questions: list[str] = Field(default_factory=list, max_length=2)
    prompt: str
    model: str | None
    attempts: int
    usage: list[dict[str, int | str | None]]
    latency_ms: int
    confidence_reasons: list[str]


class Run(Related):
    revision: str
    data: Decision
    confidence: float = Field(ge=0, le=1)
    score: Score | None
