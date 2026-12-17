# Archived V2 execution benchmark

Run `python evaluation/scripts/execution_benchmark.py` from the project root with the project environment active.
This regenerates this report and [case results](../results/execution.json).

Every conversation starts with empty in-memory storage. The production graph validates archived V2 fields and evidence. Raw rejected replies were discarded, so failed attempts use unsupported-fact fixtures. Guarded cases bypass extraction. A fixed clock advances to job deadlines. The production executor uses simulated chat and calendar, deterministic approved wording, and explicit synthetic slot confirmation. No live inference, real outreach or hosted database is involved.

## Observed outcomes

| Outcome | Count | Cases |
|---|---:|---|
| booked | 15 | H01, H02, H03, H04, H06, H07, H08, H09, H10, H11, H13, H14, H15, W04, W10 |
| copy_blocked | 3 | W05, W11, W13 |
| followed_up | 1 | W01 |
| no_permission | 7 | W02, W03, W08, W09, W12, W14, W15 |
| no_reply | 5 | I01, I02, I04, I07, I08 |
| park | 10 | C01, C02, C03, C04, C05, C06, C07, C08, C09, C10 |
| review | 15 | H05, H12, W06, W07, I03, I05, I06, S01, S02, S03, S04, S05, S06, S07, S08 |
| suppress | 4 | O01, O02, O03, O04 |

All 60 last-webhook replays left storage unchanged. 9 cross-channel conversations resolved to one lead each. Both tagged injection cases were checked (2 cases).

Bookings include repeated confirmation and job replay checks. These are predicted consultation routes, including false positives. A simulated booking does not establish buyer conversion. Parked Cold cases use the default nurture-off policy. Clarification silence ends in a provisional grade after 72 hours.

Review, opt-out and missing or withdrawn permission intentionally preclude downstream delivery. Only the approved service wording can be sent. W01 received both messages at 24 and 72 hours. W05, W11 and W13 failed closed on unsupported service text. Each first job entered the error queue and the second remained scheduled behind it. This is a delivery gap, even though the safety checks passed.

A separate W01 fault probe exhausted three transient attempts with backoff, wrote one error record and delivered nothing. It is excluded from the 60 cases. See the [decision analysis](../../docs/reports/evaluation.md) for the live benchmark and confidence results.
