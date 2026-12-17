"""Describe archived decisions without fitting or changing a model."""

import json
from collections import Counter

import run

BANDS = [
    (0, 0.55, "0 to <0.55"),
    (0.55, 0.85, "0.55 to <0.85"),
    (0.85, 1.01, "0.85 to 1"),
]


def summarize(rows: list[dict], labels: dict) -> dict:
    def correct(r):
        expected = labels[r["id"]]
        return r["route"] == expected["route"] and (
            expected["grade"] is None or r["grade"] == expected["grade"]
        )

    bands = []
    for lo, hi, label in BANDS:
        group = [
            r
            for r in rows
            if r["confidence"] is not None and lo <= r["confidence"] < hi
        ]
        n = len(group)
        hits = sum(map(correct, group))
        bands.append(
            {
                "interval": label,
                "n": n,
                "correct": hits,
                "observed": round(hits / n, 4) if n else None,
                "mean": round(sum(r["confidence"] for r in group) / n, 4)
                if n
                else None,
                "reviews": [r["id"] for r in group if r["reviewed"]],
            }
        )
    hot = [r for r in rows if labels[r["id"]]["grade"] == "HOT"]
    return {
        "bands": bands,
        "unavailable": dict(
            Counter(r["status"] for r in rows if r["confidence"] is None)
        ),
        "hot_grades": sum(r["grade"] == "HOT" for r in hot),
        "hot_routes": dict(Counter(r["route"] for r in hot)),
        "hot_exceptions": {
            r["id"]: r["route"] for r in hot if r["route"] != "consultation"
        },
    }


def analyze() -> dict:
    labels = {case["id"]: case["expected"] for case in run.labels()}
    path = run.BASE / "results/paired-01/predictions.jsonl"
    rows = list(map(json.loads, path.read_bytes().splitlines()))
    if Counter((r["id"], r["prompt"]) for r in rows) != Counter(
        (key, p) for key in labels for p in ("v1", "v2")
    ):
        raise ValueError("Incomplete or duplicate paired archive")
    return {
        p: summarize([r for r in rows if r["prompt"] == p], labels)
        for p in ("v1", "v2")
    }


def plot(stats: dict) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    matplotlib.rcParams.update({"svg.hashsalt": "leadpilot", "svg.fonttype": "none"})
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
    for ax, (version, summary) in zip(axes, stats.items(), strict=True):
        bands = summary["bands"]
        for offset, metric, color in [
            (-0.18, "mean", "#43568b"),
            (0.18, "observed", "#087769"),
        ]:
            ax.bar(
                [i + offset for i in range(3)],
                [b[metric] * 100 for b in bands],
                width=0.34,
                color=color,
                label="Mean heuristic" if metric == "mean" else "Correct decisions",
            )
        ax.set_xticks(range(3), [f"{b['interval']}\nn = {b['n']}" for b in bands])
        ax.set_title(version.upper(), loc="left", fontweight="bold")
        ax.set_ylim(0, 105)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Percent")
    fig.suptitle(
        "Heuristic confidence and observed decision correctness", fontweight="bold"
    )
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="lower center", ncol=2, frameon=False
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(run.BASE / "figures/confidence.svg", metadata={"Date": None})
    plt.close(fig)
    # Matplotlib terminates some path coordinates with a redundant space.
    chart = run.BASE / "figures/confidence.svg"
    chart.write_bytes(
        b"\n".join(line.rstrip() for line in chart.read_bytes().splitlines()) + b"\n"
    )


if __name__ == "__main__":
    data = analyze()
    plot(data)
    (run.BASE / "results/confidence.json").write_bytes(
        (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()
    )
    print(data)
