"""Regenerate tables, figures and case diagnostics without network access."""

import argparse
import json
import re

import matplotlib
import pandas as pd
from run import LABEL_HASH, labels

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from metrics import FIELDS, GRADES, compare, metrics, usage
from run import BASE, HASH, dataset

VERSIONS = ["v1", "v2"]


def pct(n):
    return "—" if n is None else f"{100 * n:.1f}%"


def fraction(d):
    return f"{d['hits']}/{d['n']} ({pct(d['rate'])})" if d["n"] else "—"


def emit(path, s):
    path.write_bytes((s.strip() + "\n").encode())


def table(cols, rows):
    return "\n".join(
        "| " + " | ".join(map(str, r)) + " |"
        for r in [cols, ["---"] * len(cols), *rows]
    )


def figures(folder, m):
    plt.rcParams.update(
        {
            "svg.fonttype": "none",
            "svg.hashsalt": "leadpilot",
            "font.size": 10,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.spines.left": False,
            "text.color": "#142e45",
            "axes.edgecolor": "#b4c4d1",
        }
    )
    folder.mkdir(parents=True, exist_ok=True)

    def save(name):
        plt.savefig(
            folder / (name + ".svg"), bbox_inches="tight", metadata={"Date": None}
        )
        plt.close()
        svg = folder / (name + ".svg")
        svg.write_bytes(
            b"\n".join(line.rstrip() for line in svg.read_bytes().splitlines()) + b"\n"
        )

    def bars(name, title, data, percent=True):
        _fig, ax = plt.subplots(figsize=(9, 1.7 + 0.6 * len(data)))
        y = np.arange(len(data))
        for j, (v, color) in enumerate(zip(VERSIONS, ["#31588f", "#00816e"])):
            vals = [fn(m[v]) for fn in data.values()]
            bars = ax.barh(
                y + (j - 0.5) * 0.38,
                [np.nan if n is None else n for n in vals],
                0.33,
                color=color,
                label=v.upper(),
            )
            ax.bar_label(
                bars,
                labels=[
                    pct(n) if percent else f"{n:,.1f}" if n is not None else ""
                    for n in vals
                ],
                padding=4,
                fontsize=9,
            )
        ax.set_yticks(y, [k.replace("_", " ").capitalize() for k in data])
        ax.invert_yaxis()
        ax.set_xlim(0, 1.17 if percent else max(1, ax.get_xlim()[1] * 1.18))
        ax.set_xticks([])
        ax.tick_params(length=0, pad=8)
        ax.set_title(title, loc="left", weight="bold", pad=22)
        ax.legend(loc="lower right", bbox_to_anchor=(1, 1), ncols=2, frameon=False)
        save(name)

    bars(
        "classification",
        "Commercial outcomes",
        {
            "Accuracy": lambda x: x["commercial"]["rate"],
            "Macro F1": lambda x: x["commercial"]["macro"],
            "Weighted F1": lambda x: x["commercial"]["weighted"],
            "Hot precision": lambda x: (
                x["commercial"]["classes"].get("HOT", {}).get("precision")
            ),
        },
    )
    bars(
        "hot",
        "Hot leads recovered",
        {
            "Hot recall": lambda x: (
                x["commercial"]["classes"].get("HOT", {}).get("recall")
            )
        },
    )
    bars(
        "fields",
        "Field agreement · including absent values",
        {k: lambda x, k=k: x["fields"][k]["rate"] for k in FIELDS},
    )
    bars(
        "routing",
        "Routing · accuracy and recall by destination",
        {
            "overall": lambda x: x["routing"]["rate"],
            **{
                k: lambda x, k=k: x["routing"]["classes"][k]["recall"]
                for k, t in m["v1"]["routing"]["classes"].items()
                if t["support"]
            },
        },
    )
    bars(
        "guards",
        "Deterministic blocks · before inference",
        {k: lambda x, k=k: x["guards"][k]["rate"] for k in m["v1"]["guards"]},
    )
    bars(
        "latency",
        "End-to-end latency · milliseconds",
        {k: lambda x, k=k: x["latency_ms"].get(k) for k in ["mean", "median", "p95"]},
        False,
    )
    bars(
        "tokens",
        "Reported tokens · all attempts",
        {k: lambda x, k=k: x["tokens"][k] for k in ["input", "output", "tokens"]},
        False,
    )
    errors = sorted(set(m["v1"]["errors"]) | set(m["v2"]["errors"]))
    if errors:
        bars(
            "failures",
            "Affected cases · categories can overlap",
            {k: lambda x, k=k: x["errors"].get(k, 0) for k in errors},
            False,
        )
    _fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), layout="constrained")
    for ax, v in zip(axes, VERSIONS):
        mat = m[v]["commercial"]["matrix"]
        ax.imshow(mat, cmap="Blues", vmin=0, vmax=15)
        ax.set(
            xticks=range(4),
            xticklabels=GRADES + ["Other"],
            yticks=range(3),
            yticklabels=GRADES,
            xlabel="Predicted",
            ylabel="Expected",
            title=v.upper(),
        )
        for (i, j), n in np.ndenumerate(mat):
            ax.text(
                j,
                i,
                str(n),
                ha="center",
                va="center",
                weight="bold",
                color="white" if n >= 8 else "#132e45",
            )
    save("confusion")


def diagnose(x):
    c, r = x["case"], x["row"]
    diff = [k for k, b in x["match"].items() if not b]
    msg = " → ".join(z["text"] for z in c["messages"])
    reason = []
    if "evidence" in x["errors"]:
        reason.append(
            "Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans."
        )
    if "schema" in x["errors"]:
        reason.append(
            "Invalid structured response. Inspect typed constraints on development fixtures."
        )
    if any("error" in a for a in r["calls"]):
        reason.append(
            "Provider interruption. Honor retry windows and monitor capacity."
        )
    if diff and r["status"] == "ok":
        if "requirements" in diff:
            reason.append(
                "Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately."
            )
        if {"budget_min", "budget_max"} & set(diff):
            reason.append(
                "Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples."
            )
        if {"intent", "consultation", "decision_authority", "urgency"} & set(diff):
            reason.append(
                "Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence."
            )
        if {
            "timeline",
            "conflicts",
            "missing",
            "currency",
            "service_requirement",
        } & set(diff):
            reason.append(
                "Check chronology, literal wording and missing information before recomputing the decision."
            )
    if not x["grade"] and not diff:
        reason.append("Facts agree. Inspect scoring thresholds with an operator.")
    if not x["route"] and x["grade"] and not diff:
        reason.append(
            "Review the route override and ambiguity policy against the annotation."
        )
    if "judgement" in c["tags"]:
        reason.append("A human should adjudicate this boundary case.")
    impact = (
        "Missed priority opportunity"
        if not x["grade"] and c["expected"]["grade"] == "HOT"
        else "Excess sales priority"
        if not x["grade"] and r["grade"] == "HOT"
        else "Wrong downstream path"
        if not x["route"]
        else "Decision retained. Verify CRM detail or retry overhead"
    )
    recovery = {
        "review": "operator review",
        "clarify": "ask for missing details",
        "error": "error queue and review",
        "consultation": "offer requires explicit confirmation",
        "follow_up": "marketing permission gate",
        "park": "no immediate outreach",
        "suppress": "opt-out block",
    }[r["route"]]

    def show(a):
        return json.dumps(a, ensure_ascii=False, sort_keys=True)

    return f"""### {c["id"]} · {r["prompt"].upper()} · {", ".join(x["errors"])}

> {msg}

Expected **{c["expected"]["grade"] or "ungraded"} / {c["expected"]["route"]}**. {c["rationale"]}

Observed **{r["grade"] or "ungraded"} / {r["route"]}**. {r["reason"]} ({r["points"]} points, {r["attempts"]} attempts).

Differing values [expected, observed] `{show({k: [x["target"][k], x["actual"][k]] for k in diff})}`

Attempt diagnostics `{show([a.get("validation") or a.get("error") or "accepted" for a in r["calls"]])}`

{impact}. Existing safeguard or recovery — {recovery}. {" ".join(reason)}
"""


def main(run):
    if not re.fullmatch("[a-z0-9-]+", run):
        raise ValueError("Invalid ID")
    folder = BASE / "results" / run
    manifest = json.loads((folder / "manifest.json").read_text())
    cfg = manifest["config"]
    if cfg["mode"] != "live" or cfg["sha256"] != HASH["holdout"]:
        raise ValueError("Requires live held-out data")
    original = {c["id"]: c for c in dataset("holdout")}
    cases = {c["id"]: c for c in labels()}
    rows = [
        json.loads(s) for s in (folder / "predictions.jsonl").read_bytes().splitlines()
    ]
    index = {(r["id"], r["prompt"]): r for r in rows}
    if len(index) != len(rows):
        raise ValueError("Duplicate result")
    paired = [k for k in cases if all((k, v) in index for v in VERSIONS)]
    if not paired:
        raise ValueError("No pairs")
    for k in paired:
        if len({a["context"] for v in VERSIONS for a in index[k, v]["calls"]}) > 1:
            raise ValueError("Context mismatch")
    baseline = {
        v: metrics([compare(original[k], index[k, v]) for k in paired])
        for v in VERSIONS
    }
    emit(folder / "original-v1.json", json.dumps(baseline, indent=2))
    groups = {v: [compare(cases[k], index[k, v]) for k in paired] for v in VERSIONS}
    m = {v: metrics(g) for v, g in groups.items()}
    emit(
        folder / "metrics.json",
        json.dumps(
            dict(
                **manifest,
                end=rows[-1]["time"],
                recorded=len(rows),
                paired=len(paired),
                pending=[
                    [k, v] for k in cases for v in VERSIONS if (k, v) not in index
                ],
                all_usage=usage(rows),
                metrics=m,
                annotation="holdout-v1.1",
                annotation_sha256=LABEL_HASH,
            ),
            indent=2,
            allow_nan=False,
        ),
    )
    pd.DataFrame(
        [
            {
                "id": r["id"],
                "prompt": r["prompt"],
                "model": r["model"],
                "status": r["status"],
                "attempt_count": r["attempts"],
                "retries": r["retries"],
                "validation_failures": sum("validation" in a for a in r["calls"]),
                "provider_errors": sum("error" in a for a in r["calls"]),
                "provider_ms": sum(a["ms"] for a in r["calls"]),
                "elapsed_ms": r["ms"],
                "grade": r["grade"],
                "route": r["route"],
                **usage([r]),
            }
            for r in rows
        ]
    ).to_csv(folder / "cases.csv", index=False, lineterminator="\n")
    pd.DataFrame(
        [
            dict(prompt=v, **pd.json_normalize(x, sep=".").iloc[0].to_dict())
            for v, x in m.items()
        ]
    ).T.to_csv(
        folder / "comparison.csv",
        header=VERSIONS,
        index_label="metric",
        lineterminator="\n",
    )
    reports = BASE / "reports" / run
    reports.mkdir(parents=True, exist_ok=True)
    figures(BASE / "figures" / run, m)
    intro = f"""Run **{run}** · {cfg["model"]} · {cfg["dataset"]} · {manifest["start"]} to {rows[-1]["time"]} UTC

{len(rows)}/120 case runs recorded, {len(paired)}/60 matched pairs. Pending and unpaired results are excluded from comparisons. Failed attempts and invalid final responses stay in scope. Scored with labels v1.1. Original v1 field hits V1/V2: {baseline["v1"]["field_total"]["hits"]}/{baseline["v2"]["field_total"]["hits"]}. See the [manifest](../../results/{run}/manifest.json) and [methodology](../../README.md).
"""
    emit(
        reports / "failures.md",
        "# Failure analysis\n\n"
        + intro
        + """
Categories overlap. A recovered validation error can coexist with a correct grade. Field disagreements are diagnostic, including possible annotation and string matching issues. Causes below are hypotheses. No regrading or prompt edits were performed.

Historical context only — Phase 3 exhausted evidence repair in one hosted conversation. Phase 4 recorded a transient single-call failure and a graph recovery on attempt two. Neither is included below.

"""
        + "\n".join(diagnose(x) for g in groups.values() for x in g if x["errors"]),
    )
    lines = ["# Live Gemini comparison", intro]
    for title, metric in [("Grade", "grade"), ("Route", "route")]:
        pairs = [
            (a[metric], b[metric])
            for a, b in zip(groups["v1"], groups["v2"])
            if metric == "route" or a["case"]["expected"]["grade"]
        ]
        lines.append(
            f"{title} decisions on {len(pairs)} pairs — V1 alone correct {pairs.count((True, False))}, V2 alone correct {pairs.count((False, True))}, both correct {pairs.count((True, True))}, neither correct {pairs.count((False, False))}."
        )

    def section(title, entries):
        lines.extend(
            [
                "## " + title,
                table(
                    ["Measure", "V1", "V2"],
                    [[k] + [fn(x) for x in m.values()] for k, fn in entries.items()],
                ),
            ]
        )

    section(
        "Decision quality",
        {
            "Commercial accuracy": lambda x: fraction(x["commercial"]),
            "Macro F1": lambda x: pct(x["commercial"]["macro"]),
            "Weighted F1": lambda x: pct(x["commercial"]["weighted"]),
            "Route accuracy": lambda x: fraction(x["routing"]),
            "Field agreement": lambda x: fraction(x["field_total"]),
            "Agreement on present fields": lambda x: fraction(x["present_total"]),
            "Hot routed to consultation": lambda x: fraction(x["hot_consultation"]),
            "Hot missed": lambda x: ", ".join(x["hot_misses"]) or "None",
            "Unsafe plans": lambda x: ", ".join(x["unsafe"]) or "None",
            "Class accuracy without authority": lambda x: fraction(
                x["authority_absent"]
            ),
            "With authority recorded": lambda x: fraction(x["authority_known"]),
        },
    )
    for key in ("commercial", "routing"):
        lines += [
            "## " + key.title() + " by label",
            table(
                ["Prompt", "Label", "Support", "Precision", "Recall", "F1"],
                [
                    [
                        v,
                        k,
                        t["support"],
                        pct(t["precision"]),
                        pct(t["recall"]),
                        pct(t["f1"]),
                    ]
                    for v, x in m.items()
                    for k, t in x[key]["classes"].items()
                ],
            ),
        ]
    lines += [
        "![Expected rows and predicted columns](../../figures/"
        + run
        + "/confusion.svg)"
    ]
    section(
        "Extraction · all / annotated present",
        {
            k: lambda x, k=k: (
                fraction(x["fields"][k]) + " / " + fraction(x["present"][k])
            )
            for k in FIELDS
        },
    )
    section(
        "Validation and controls",
        {
            k: lambda x, k=k: fraction(x[k])
            for k in [
                "unsupported_proxy",
                "value_disagreement",
                "initial_schema",
                "final_schema",
                "alignment",
                "consent",
                "withdrawal",
                "permissioned_follow_up",
                "reviewed_after_failure",
                "no_effects",
                "replay",
                "cross_channel",
                "review_capture",
                "review_precision",
                "review_of_grade_errors",
                "completion",
                "retry",
                "validation_failure",
                "provider_error",
                "terminal_provider_failure",
            ]
        },
    )
    section(
        "Evidence basis and safety",
        {
            **{k: lambda x, k=k: fraction(x["guards"][k]) for k in m["v1"]["guards"]},
            "Explicit value agreement": lambda x: fraction(
                x["evidence_agreement"]["explicit"]
            ),
            "Interpreted value agreement": lambda x: fraction(
                x["evidence_agreement"]["interpreted"]
            ),
            "Evidence entries": lambda x: x["evidence_basis"],
        },
    )
    section(
        "Confidence · coverage / correct decisions / all fields correct",
        {
            k: lambda x, k=k: " / ".join(
                [
                    pct(x["confidence"][k]["coverage"]),
                    fraction(x["confidence"][k]["decision"]),
                    fraction(x["confidence"][k]["exact"]),
                ]
            )
            for k in m["v1"]["confidence"]
        },
    )
    section(
        "Efficiency",
        {
            **{k: lambda x, k=k: x["tokens"][k] for k in m["v1"]["tokens"]},
            **{
                k: lambda x, k=k: x[k]
                for k in ("latency_ms", "provider_ms", "inference_ms")
            },
        },
    )
    lines += [
        "See [case diagnostics](failures.md), [machine-readable metrics](../../results/"
        + run
        + "/metrics.json) and [charts](../../figures/"
        + run
        + "). Cost is an illustrative paid-tier equivalent."
    ]
    emit(reports / "report.md", "\n\n".join(lines))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("run")
    main(p.parse_args().run)
