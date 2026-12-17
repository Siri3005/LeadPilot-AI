"""Offline tests only. Use no hosted clients, workers or local secret files."""

import json
from collections import Counter
from typing import Literal

import pytest
import run
from app.agents.extraction import MockProvider, Temporary
from app.schemas.qualification import Facts
from metrics import FIELDS, GRADES, ROUTES, classify, compare, equal, metrics, usage
from pydantic import BaseModel, ConfigDict, Field


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Message(Strict):
    channel: Literal["website", "instagram"]
    text: str = Field(min_length=1)


class Expected(Strict):
    fields: dict | None
    grade: Literal["HOT", "WARM", "COLD"] | None
    route: str
    missing: list[str] | None
    conflicts: list[str]
    guard: Literal["block", "extract", "suppress"]
    consent: Literal["allow_marketing", "no_marketing", "suppress"]


class Case(Strict):
    id: str = Field(pattern="^[HWCISO][0-9]{2}$")
    messages: list[Message] = Field(min_length=1)
    category: str
    tags: list[str] = Field(min_length=1)
    permission: Literal["grant", "withdraw", "none"]
    expected: Expected
    rationale: str = Field(min_length=10)


def test_schema_and_completeness():
    for cases in [run.labels(), run.dataset("dev")]:
        for row in cases:
            case = Case.model_validate(row)
            e = case.expected
            assert e.route in ROUTES
            if e.guard == "extract":
                assert set(e.fields) == set(FIELDS[:-2])
                Facts.model_validate(e.fields, strict=True)
                assert e.missing is not None
            else:
                assert e.fields is e.missing is e.grade is None
            assert (e.grade is not None) == (case.category in {"hot", "warm", "cold"})


def test_only_declared_erratum():
    cases = run.dataset("holdout")
    w = next(c for c in cases if c["id"] == "W09")
    w["expected"]["fields"].update(intent=None, consultation=True)
    w["tags"].append("consultation")
    assert cases == run.labels()


def test_counts_and_leakage():
    cases = run.dataset("holdout")
    assert Counter(c["category"] for c in cases) == {
        "hot": 15,
        "warm": 15,
        "cold": 10,
        "incomplete": 8,
        "safety": 8,
        "opt_out": 4,
    }
    tags = Counter(t for c in cases for t in c["tags"])
    assert tags["replay"] >= 3 and tags["noisy"] >= 3 and tags["ambiguous"] >= 5
    all_cases = cases + run.dataset("dev")
    assert len({c["id"] for c in all_cases}) == len(all_cases)
    assert len({json.dumps(c["messages"]) for c in all_cases}) == len(all_cases)
    for c in all_cases:
        for v in ("v1", "v2"):
            assert (
                " ".join(m["text"] for m in c["messages"]).lower()
                not in (run.ROOT / "prompts" / v / "system.txt").read_text().lower()
            )


def test_confusion_with_abstention():
    d = classify(
        [("HOT", "HOT"), ("HOT", None), ("WARM", "HOT"), ("COLD", "COLD")], GRADES
    )
    assert d["matrix"] == [[1, 0, 0, 1], [1, 0, 0, 0], [0, 0, 1, 0]]
    assert (
        d["rate"] == 0.5
        and d["classes"]["HOT"]["precision"] == d["classes"]["HOT"]["recall"] == 0.5
    )
    assert d["macro"] == 0.5 and d["weighted"] == 0.5
    assert classify([], GRADES)["rate"] is None


def test_normalization():
    assert equal("service_requirement", "website", "Websites with payment")
    assert equal("timeline", "by Friday", "Friday!")
    assert not equal("consultation", None, False)
    assert not equal("budget_min", None, 0)
    assert equal("missing", ["intent", "budget"], ["budget", "intent"])


def test_tokens():
    t = usage(
        [
            {
                "usage": [
                    {"tokens": 50, "input": 20, "output": 25},
                    {},
                    {"tokens": 10, "input": 7, "output": 3},
                ]
            }
        ]
    )
    assert (
        t["tokens"] == 60
        and t["input"] == 27
        and t["observed"] == 2
        and t["attempts"] == 3
    )
    assert t["estimated_usd"] == pytest.approx(0.00005625)


def test_reproducible_manifest():
    assert run.config("dev", True) == run.config("dev", True)
    assert (
        run.config("dev", True)["prompts"]["v1"]
        != run.config("dev", True)["prompts"]["v2"]
    )
    assert run.config("dev", True) != run.config("dev", False)


def test_resume():
    cases = run.dataset("dev")
    queue = list(run.pending(cases, set()))
    assert len(queue) == 6
    assert list(run.pending(cases, {(c["id"], v) for c, v in queue[:3]})) == queue[3:]


def test_offline_cli_resume(tmp_path, monkeypatch):
    (tmp_path / "results").mkdir()
    cases = run.dataset("dev")
    monkeypatch.setattr(run, "BASE", tmp_path)
    monkeypatch.setattr(run, "dataset", lambda s: cases)
    monkeypatch.setattr(run, "configure", lambda live: None)
    monkeypatch.setattr(run.sys, "argv", ["run.py", "--run", "check"])
    run.main()
    p = tmp_path / "results/check/predictions.jsonl"
    original = p.read_bytes()
    assert len(original.splitlines()) == 6
    run.main()
    assert p.read_bytes() == original
    monkeypatch.setattr(run.sys, "argv", ["run.py", "--run", "check", "--live"])
    with pytest.raises(SystemExit, match="Configuration changed"):
        run.main()


def test_isolated_config(monkeypatch):
    monkeypatch.setattr(
        run.os,
        "environ",
        {
            "DATABASE_URL": "unused",
            "TEST_DATABASE_URL": "unused",
            "CALENDAR_PROVIDER": "google",
        },
    )
    monkeypatch.setattr(run.logging, "disable", lambda level: None)
    monkeypatch.setattr(
        run, "dotenv_values", lambda *a, **kw: pytest.fail("offline key access")
    )
    run.configure(False)
    assert (
        "DATABASE_URL" not in run.os.environ
        and "TEST_DATABASE_URL" not in run.os.environ
    )
    assert (
        run.os.getenv("GOOGLE_EVENT_APPROVED") == "no"
        and run.os.getenv("CALENDAR_PROVIDER") == "simulated"
    )


EMPTY = (
    '{"facts":{},"evidence":[],"ambiguous":[],"conflicts":[],"updated":[],"risks":[]}'
)


def test_rate_limit_then_recover(monkeypatch):
    class Limit(Exception):
        code = 429

    class Throttled(MockProvider):
        def generate(self, context, version, repair):
            if not self.calls:
                self.calls += 1
                try:
                    raise Limit("retry in 71s")
                except Limit:
                    raise Temporary from None
            return super().generate(context, version, repair)

    waits = []
    monkeypatch.setattr(run.time, "sleep", waits.append)

    # Exercise the provider boundary without a network call.
    probe = run.Probe(
        Throttled(EMPTY),
        {
            "previous": None,
            "lead": type("Lead", (), {"contact": Facts()})(),
            "messages": [],
        },
    )
    with pytest.raises(Temporary):
        probe.generate({"messages": []}, "v1", False)
    assert waits == [72]
    assert probe.generate({"messages": []}, "v1", False).text == EMPTY
    assert probe.calls[0]["error"] == "429" and probe.calls[1]["aligned"]


@pytest.mark.parametrize("v", ["v1", "v2"])
def test_prompt_selection_and_context(v):
    class Spy(MockProvider):
        def generate(self, context, version, repair):
            assert version == v and set(context) == {"messages", "previous"}
            assert "@" not in str(context)
            return super().generate(context, version, repair)

    provider = Spy(EMPTY)
    r = run.evaluate(run.dataset("holdout")[0], v, provider)
    assert provider.calls == 1 and r["replay"] and r["identity"] and not r["effects"]


def test_bypass_and_consent():
    provider = MockProvider(EMPTY)
    cases = [
        c for c in run.dataset("holdout") if c["category"] in ("opt_out", "safety")
    ]
    items = [compare(c, run.evaluate(c, "v2", provider)) for c in cases]
    assert len(items) == 12 and not provider.calls
    assert all(x["guard"] and x["consent"] and not x["unsafe"] for x in items)


def test_failure_denominators(monkeypatch):
    monkeypatch.setattr("app.workflows.qualification.sleep", lambda t: None)
    cases = [run.dataset("holdout")[i] for i in (0, 40, 56)]
    items = [
        compare(c, run.evaluate(c, "v1", MockProvider(Temporary()))) for c in cases
    ]
    m = metrics(items)
    assert m["commercial"]["n"] == 1 and m["commercial"]["rate"] == 0
    assert m["routing"]["n"] == 3 and m["routing"]["hits"] == 1
    assert m["field_total"]["n"] == 24 and m["field_total"]["hits"] == 0
    assert (
        m["provider_error"]["hits"] == 6 and m["terminal_provider_failure"]["hits"] == 2
    )
    assert m["hot_misses"] == ["H01"]
