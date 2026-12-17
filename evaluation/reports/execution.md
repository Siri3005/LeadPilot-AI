# Archived V2 execution benchmark

Run `python evaluation/scripts/execution_benchmark.py` from the project root with the project environment active.
This regenerates this report and [case results](../results/execution.json).

Every conversation starts with empty in-memory storage. The production graph validates archived V2 fields and evidence. Raw rejected replies were discarded, so failed attempts use unsupported-fact fixtures. Guarded cases bypass extraction. A fixed clock advances to job deadlines. The production executor uses simulated chat and calendar, deterministic approved wording, and explicit synthetic slot confirmation. No live inference, real outreach or hosted database is involved.

## Observed outcomes

| Outcome | Count | Cases |
|---|---:|---|
| booked | 15 | H01, H02, H03, H04, H06, H07, H08, H09, H10, H11, H13, H14, H15, W04, W10 |
| followed_up | 4 | W01, W05, W11, W13 |
| no_permission | 7 | W02, W03, W08, W09, W12, W14, W15 |
| no_reply | 5 | I01, I02, I04, I07, I08 |
| park | 10 | C01, C02, C03, C04, C05, C06, C07, C08, C09, C10 |
| review | 15 | H05, H12, W06, W07, I03, I05, I06, S01, S02, S03, S04, S05, S06, S07, S08 |
| suppress | 4 | O01, O02, O03, O04 |

All 60 last-webhook replays left storage unchanged. 9 cross-channel conversations resolved to one lead each. Both tagged injection cases were checked (2 cases).

Bookings include repeated confirmation and job replay checks. These are predicted consultation routes, including false positives. A simulated booking does not establish buyer conversion. Parked Cold cases use the default nurture-off policy. Clarification silence ends in a provisional grade after 72 hours.

## Warm delivery comparison

The [baseline report](execution-before.md) and [original results](../results/execution-before.json) informed this fix. This is a regression replay of the same cases, not independent held-out evidence.

| Observed outcome | Before | After |
|---|---:|---:|
| Both messages completed | 1 | 4 |
| Blocked by copy policy | 3 | 0 |
| No active permission | 7 | 7 |

Of the completed sequences, 4 used approved category labels. Delivery occurred at 24 and 72 simulated hours. W05, W11 and W13 previously failed on descriptive service text. The revised template never copies free-form qualifiers. Replaying each completed job produced no extra delivery.

A separate W01 fault probe exhausted three transient attempts with backoff, wrote one error record and delivered nothing. The dependent second job was cancelled with an audited prerequisite failure. It is excluded from the 60 cases. See the [decision analysis](../../docs/reports/evaluation.md) for the live benchmark and confidence results.
