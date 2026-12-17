"""Offline sensitivity analysis after annotation, never used for labelling."""

import json
import os
from unittest.mock import patch

from app.schemas.qualification import Facts
from app.services.scoring import score
from run import BASE, dataset, labels


def audit() -> dict:
    results = {}
    with patch.dict(os.environ, SERVICE_CATALOG="", BUDGET_FLOORS="{}"):
        for split, cases in [("dev", dataset("dev")), ("held_out", labels())]:
            scenarios = []
            for case in cases:
                e = case["expected"]
                if not e["fields"]:
                    continue
                facts = Facts(**e["fields"], email="fiction@example.invalid")
                row = {"case": case["id"], "label": e["grade"]}
                for name, change in [
                    ("annotated", {}),
                    ("authority_unknown", {"decision_authority": None}),
                    (
                        "budget_unknown",
                        {"budget_min": None, "budget_max": None, "currency": None},
                    ),
                    ("currency_unknown", {"currency": None}),
                    ("urgency_unknown", {"urgency": None}),
                    ("timeline_unknown", {"timeline": None, "urgency": None}),
                ]:
                    result = score(facts.model_copy(update=change))
                    row[name] = {
                        "grade": result.grade,
                        "points": result.points,
                        "reason": result.reason,
                    }
                scenarios.append(row)
            results[split] = scenarios
    return results


if __name__ == "__main__":
    (BASE / "results/rubric.json").write_bytes(
        (json.dumps(audit(), indent=2) + "\n").encode()
    )
