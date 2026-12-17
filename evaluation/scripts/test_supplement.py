"""The committed evidence must be reproducible without provider access."""

import json

import execution_benchmark as execution
import reliability
import run


def test_execution_archive():
    result = execution.benchmark()
    assert result == json.loads((run.BASE / "results/execution.json").read_bytes())
    assert execution.markdown(result) == (run.BASE / "reports/execution.md").read_text(
        encoding="utf8"
    )
    rows = result["cases"]
    assert len(rows) == 60 and sum(x["cross_channel"] for x in rows) == 9
    assert all(x["replay"] for x in rows)
    assert [x["outcome"] for x in rows if x["injection"]] == ["review", "review"]
    assert result["outcomes"]["booked"] == 15
    assert result["separate_fault_probe"]["events"]["attempt"] == 3


def test_confidence_archive():
    stats = reliability.analyze()
    assert stats == json.loads((run.BASE / "results/confidence.json").read_bytes())
    for item in stats.values():
        assert (
            sum(item["unavailable"].values()) + sum(x["n"] for x in item["bands"]) == 60
        )
        assert sum(item["hot_routes"].values()) == 15
    assert stats["v2"]["hot_exceptions"] == {"H05": "review", "H12": "review"}
