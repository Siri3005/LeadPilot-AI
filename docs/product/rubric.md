# Lead scoring | 100 points

For a services team, a clear deliverable, urgency and a buyer ready to talk matter more than contactability alone. Gemini supplies evidence. Python owns weights, exceptions and routing so a paraphrase cannot set its own grade.

| Signal | Points awarded |
|---|---|
| Requirement · 20 | Stated in-scope service 20. Unknown or catalog mismatch 0. |
| Budget · 25 | Lower bound meets configured floor 25. Amount and currency with fit unknown 15. Amount alone 5. Missing, below floor or mismatch 0. No currency conversion. |
| Timeline · 20 | Urgent with timeline 20. Other timeline 10. Missing 0. |
| Purchase intent · 20 | Buy or consultation 20. Explore 10. Low or unknown 0. |
| Decision authority · 10 | Explicit authority 10. Otherwise 0. |
| Contact · 5 | Email or phone 5. Otherwise 0. Presence never implies permission. |

**Hot 75–100** requires buying intent or a consultation request. Otherwise cap at Warm. Offer slots and obtain explicit confirmation. **Warm 40–74** permits consented follow-ups. **Cold 0–39** parks by default. Explicit low intent without a consultation overrides the band to Cold.

**Exceptions.** Review catalog mismatch or a ceiling below the floor. Otherwise missing service, amount, currency, timeline, intent or contact can defer grading. Ask up to two questions, grouping amount with currency. After 72 hours of silence park with a provisional audit grade. Authority is optional. Opt-out suppresses outreach. Escalate sensitive requests, conflicting identity, ambiguity, failed validation or low confidence.

**Confidence** starts at 1. Subtract 0.07 per gap, 0.04 per interpreted item, 0.22 per ambiguity and 0.10 per invalid attempt. Floor at zero and round to two decimals. Conflict or safety override gives zero. Below 0.55 triggers review. This heuristic has no probability calibration.

**Worked examples** in table order, with no budget floors configured

- Urgent CRM buyer with authority and contact — 20 + 15 + 20 + 20 + 10 + 5 = 90, Hot.
- Exploring CRM next quarter — 20 + 15 + 10 + 10 + 0 + 5 = 60, Warm.
- Browsing designs with contact and no purchase plan — 20 + 0 + 0 + 0 + 0 + 5 = 25, Cold.

[Policy implementation](../../backend/app/services/scoring.py) · [Sensitivity and limitations](scoring.md)
