"""Business policy only. No provider calls or model-supplied points."""
import json
import os

from app.schemas.qualification import Breakdown, Facts, Score

QUESTIONS = {
    "service": "What would you like us to help you build or improve?",
    "budget": "What budget range and currency are you considering?",
    "currency": "Which currency is your budget in?",
    "timeline": "When would you like the project to be ready?",
    "intent": "Are you exploring options or ready to discuss next steps?",
    "contact": "Which email address or phone number would you prefer for a reply?",
}


def missing(f: Facts) -> list[str]:
    budget = f.budget_min is not None or f.budget_max is not None
    required = {
        "service": bool(f.service_requirement), "budget": budget,
        "currency": not budget or bool(f.currency), "timeline": bool(f.timeline),
        "intent": bool(f.intent or f.consultation), "contact": bool(f.email or f.phone),
    }
    return [key for key, present in required.items() if not present]


def grade(points: int) -> str:
    return "HOT" if points >= 75 else "WARM" if points >= 40 else "COLD"


def budget_floors() -> dict[str, dict[str, int]]:
    try:
        floors = json.loads(os.getenv("BUDGET_FLOORS", "{}"))
        if isinstance(floors, dict) and all(
            isinstance(prices, dict) and all(
                len(code) == 3 and code.isupper() and type(amount) is int and amount >= 0
                for code, amount in prices.items()
            ) for prices in floors.values()
        ):
            return floors
    except ValueError:
        pass
    raise RuntimeError("Invalid budget policy configuration")


def score(f: Facts) -> Score:
    services = {s.strip().casefold() for s in os.getenv("SERVICE_CATALOG", "").split(",") if s.strip()}
    floors = budget_floors()
    service = (f.service_requirement or "").casefold()
    mismatch = bool(service and services and service not in services)
    ceiling = f.budget_max
    floor = floors.get(service, {}).get(f.currency)
    under = floor is not None and ceiling is not None and ceiling < floor
    budget = ceiling is not None or f.budget_min is not None
    suitable = floor is not None and f.budget_min is not None and f.budget_min >= floor
    parts = {}

    def add(key: str, points: int, reason: str) -> None:
        parts[key] = Breakdown(points=points, reason=reason)

    add("service", 20 if service and not mismatch else 0,
        "Outside configured catalog" if mismatch else "Service stated" if service else "Unknown")
    if under or not budget or mismatch:
        add("budget", 0, "Below configured floor" if under else "Unavailable or service mismatch")
    elif suitable:
        add("budget", 25, "Confirmed minimum meets configured floor")
    elif f.currency:
        add("budget", 15, "Amount and currency known, fit unconfirmed")
    else:
        add("budget", 5, "Amount only")
    add("timeline", (20 if f.urgency == "urgent" else 10) if f.timeline else 0,
        (f.urgency or "Timeline stated") if f.timeline else "Unknown")
    add("intent", 20 if f.intent == "buy" or f.consultation else 10 if f.intent == "explore" else 0,
        "Consultation requested" if f.consultation else f.intent or "Unknown")
    add("authority", 10 if f.decision_authority else 0,
        "Decision maker" if f.decision_authority else "Not established")
    add("contact", 5 if f.email or f.phone else 0, "Provided" if f.email or f.phone else "Missing")
    total = sum(part.points for part in parts.values())
    label = grade(total)
    reason = "Threshold met"
    if mismatch or under:
        label, reason = None, "Commercial fit needs review"
    elif f.intent == "low" and not f.consultation:
        label, reason = "COLD", "Explicit low purchase intent"
    elif missing(f):
        label, reason = None, "Insufficient information"
    elif label == "HOT" and not (f.intent == "buy" or f.consultation):
        label, reason = "WARM", "No explicit buying or consultation signal"
    return Score(points=total, grade=label, breakdown=parts, reason=reason)


def confidence(gaps: list[str], interpreted: int, issues: int,
               failed: int, conflict: bool) -> tuple[float, list[str]]:
    reasons = [f"{len(gaps)} missing", f"{interpreted} interpreted", f"{issues} ambiguous",
               f"{failed} failed attempts"]
    if conflict:
        return 0.0, reasons + ["Conflict or safety override"]
    value = 1 - .07 * len(gaps) - .04 * interpreted - .22 * issues - .1 * failed
    return round(max(0, value), 2), reasons
