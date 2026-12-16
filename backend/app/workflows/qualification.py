"""A single graph for manual qualification and durable inbox processing."""
import os
from time import monotonic, sleep
from uuid import UUID

from langgraph.graph import END, START, StateGraph
from langsmith import tracing_context

from app.agents.extraction import Provider, Temporary
from app.guardrails.intake import RISK, STOP
from app.models.domain import ErrorRecord, HumanReview, Status as S, WebhookEvent
from app.models.actions import Event
from app.repositories.store import Repository
from app.schemas.qualification import Decision, Extraction, Facts, Run
from app.services.context import context, reconcile, snapshot
from app.services.scoring import QUESTIONS, confidence, missing, score
from app.services.status import change
from app.services.policy import plan

ELIGIBLE = {S.NEW, S.QUALIFYING, S.AWAITING_CLARIFICATION, S.SCORED, S.PARKED, S.FOLLOW_UP_SENT}


class Stale(Exception):
    pass


def qualify(repo: Repository, lead_id: UUID, provider: Provider, version: str | None = None) -> Run:
    start = monotonic()
    version = version or os.getenv("PROMPT_VERSION", "v2")
    if version not in {"v1", "v2"}:
        raise ValueError("Unknown prompt version")

    def load(s: dict) -> dict:
        with repo.transaction() as tx:
            return {**s, **snapshot(tx, lead_id)}

    def consent(s: dict) -> dict:
        lead = s["lead"]
        if lead.status == S.OPTED_OUT or lead.opted_out_at:
            return dict(s, route="suppress", reason="Opted out")
        if s["reviews"] or lead.status not in ELIGIBLE:
            return dict(s, route="review", reason="Identity conflict or protected workflow state")
        return s

    def guard(s: dict) -> dict:
        texts = [m.content for m in s["messages"]]
        if any(STOP.search(t) for t in texts):
            return dict(s, route="suppress", reason="Possible opt-out")
        if any(RISK.search(t) for t in texts):
            return dict(s, route="review", reason="Sensitive or manipulative content")
        if any(len(t) > 1500 for t in texts[-8:]) or (len(texts) > 8 and not s["previous"]):
            return dict(s, route="review", reason="Context exceeds safe extraction window")
        return dict(s, context=context(s))

    def extract(s: dict) -> dict:
        attempt = s["attempts"] + 1
        started = monotonic()
        usage = {"model": provider.model}
        try:
            reply = provider.generate(s["context"], version, bool(s["invalid"]))
            usage.update(model=reply.model, tokens=reply.tokens, input=reply.input_tokens,
                         output=reply.output_tokens)
            result = dict(s, raw=reply.text, failure=None)
        except (Temporary, TimeoutError):
            result = dict(s, failure="transient")
        except Exception:
            result = dict(s, failure="provider unavailable")
        usage["latency_ms"] = round((monotonic()-started)*1000)
        return dict(result, attempts=attempt, usage=s["usage"] + [usage])

    def validate(s: dict) -> dict:
        try:
            result = Extraction.model_validate_json(s["raw"], strict=True)
            return dict(s, **reconcile(s, result))
        except (ValueError, TypeError):
            return dict(s, failure="invalid extraction", invalid=s["invalid"] + 1)

    def failure(s: dict) -> dict:
        if s["failure"] != "provider unavailable" and s["attempts"] < 3:
            sleep(.25 * 2 ** (s["attempts"] - 1))
            return s
        return dict(s, route="review" if s["failure"] == "invalid extraction" else "error",
                    reason=s["failure"])

    def complete(s: dict) -> dict:
        gaps = missing(s["facts"])
        return dict(s, missing=gaps, facts=s["facts"].model_copy(update={"missing_critical_fields": gaps}))

    def assess(s: dict) -> dict:
        value, reasons = confidence(s["missing"],
                                    sum(e.basis == "interpreted" for e in s["evidence"]),
                                    len(s["ambiguous"]), s["invalid"], bool(s["conflicts"] or s["risks"]))
        return dict(s, confidence=value, confidence_reasons=reasons)

    def route(s: dict) -> dict:
        result = s["score"]
        if "opt_out" in s["risks"]:
            return dict(s, route="suppress", reason="Possible opt-out")
        if s["risks"] or s["conflicts"] or s["confidence"] < .55:
            return dict(s, route="review", reason="Risk, contradictory evidence or low confidence")
        if s["ambiguous"] or result.reason == "Commercial fit needs review":
            return dict(s, route="review", reason="Ambiguity or commercial fit needs review")
        if result.grade is None:
            return dict(s, route="clarify", reason="Critical information missing")
        return dict(s, route={"HOT":"consultation", "WARM":"follow_up", "COLD":"park"}[result.grade],
                    reason=result.reason)

    def persist(s: dict) -> dict:
        with repo.transaction(write=True) as tx:
            current = snapshot(tx, lead_id)
            if current["cached"]:
                return dict(s, run=current["cached"])
            if any(current[k] != s[k] for k in ("revision", "lead", "reviews")):
                raise Stale
            lead = current["lead"]
            event = tx.find(WebhookEvent, id=current["messages"][-1].webhook_id)[0]
            decision = s["route"]
            if decision == "suppress":
                if lead.status != S.OPTED_OUT:
                    change(tx, lead, S.OPTED_OUT, event)
                    tx.add(Event(lead_id=lead_id,event="consent",correlation_id=event.correlation_id,
                                 details={"source":"qualification","opt_out":True,"marketing":False}))
            elif decision in {"review", "error"}:
                if decision == "error":
                    tx.add(ErrorRecord(lead_id=lead_id, correlation_id=event.correlation_id,
                                       code="qualification_failed", attempts=s["attempts"]))
                existing = tx.find(HumanReview, webhook_id=event.id)
                if existing and existing[0].status == "resolved" and lead.status == S.QUALIFYING:
                    tx.update(existing[0].model_copy(update={"status":"open","owner":None}))
                if not existing:
                    tx.add(HumanReview(lead_id=lead_id, webhook_id=event.id,
                                       candidates=[], reason=s["reason"]))
                if lead.status in ELIGIBLE and not (existing and existing[0].status=="resolved" and lead.status==S.PARKED):
                    change(tx, lead, S.HUMAN_REVIEW, event)
            else:
                if lead.status != S.QUALIFYING:
                    lead = change(tx, lead, S.QUALIFYING, event)
                target = S.AWAITING_CLARIFICATION if decision == "clarify" else S.SCORED
                change(tx, lead, target, event)
            data = Decision(facts=s.get("facts", Facts()), evidence=s.get("evidence", []),
                            conflicts=s.get("conflicts", []), ambiguous=s.get("ambiguous", []),
                            updated=s.get("updated", []), missing=s.get("missing", []),
                            route=decision, reason=s["reason"], questions=s.get("questions", []),
                            prompt=version, model=s["usage"][-1]["model"] if s["usage"] else None,
                            attempts=s["attempts"], usage=s["usage"],
                            latency_ms=round((monotonic()-start)*1000),
                            confidence_reasons=s.get("confidence_reasons", [s["reason"]]))
            run = Run(lead_id=lead_id, revision=s["revision"], data=data,
                      confidence=s.get("confidence", 0), score=s.get("score"))
            tx.add(run)
            plan(tx, run)
            return dict(s, run=run)

    graph = StateGraph(dict)
    nodes = {"load": load, "consent": consent, "guard": guard, "extract": extract,
             "validate": validate, "failure": failure, "complete": complete,
             "score": lambda s: dict(s, score=score(s["facts"])), "confidence": assess,
             "route": route, "clarify": lambda s: dict(s, questions=[QUESTIONS[k] for k in s["missing"][:2]]),
             "persist": persist}
    for name, fn in nodes.items():
        graph.add_node(name, fn)
    graph.add_edge(START, "load")
    graph.add_conditional_edges("load", lambda s: END if s["cached"] else "consent")
    for name, nxt in [("consent", "guard"), ("guard", "extract"), ("failure", "extract")]:
        graph.add_conditional_edges(name, lambda s, step=nxt: "persist" if s.get("route") else step)
    for name, nxt in [("extract", "validate"), ("validate", "complete")]:
        graph.add_conditional_edges(name, lambda s, step=nxt: "failure" if s.get("failure") else step)
    graph.add_edge("complete", "score")
    graph.add_edge("score", "confidence")
    graph.add_edge("confidence", "route")
    graph.add_conditional_edges("route", lambda s: "clarify" if s["route"] == "clarify" else "persist")
    graph.add_edge("clarify", "persist")
    graph.add_edge("persist", END)
    with tracing_context(enabled=False):
        state = graph.compile().invoke({"attempts": 0, "invalid": 0, "usage": []})
    return state.get("run") or state["cached"]
