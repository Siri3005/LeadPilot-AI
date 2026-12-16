# Qualification rubric · initial policy

No original Prewise assignment document was present in this checkout. The user-proposed weights and cutoffs are design assumptions awaiting labeled evaluation. They are not Prewise prices or calibrated predictions. Only Python assigns points.

| Signal | Maximum | Deterministic contribution |
|---|---:|---|
| Service | 20 | Stated service 20, unknown or outside configured catalog 0 |
| Budget | 25 | Confirmed lower bound at or above configured floor 25, amount with currency but fit unknown 15, amount alone 5, unavailable or below floor or catalog mismatch 0 |
| Timeline | 20 | Timeline with urgent evidence 20, other timeline 10, absent 0 |
| Purchase intent | 20 | Buy or requested consultation 20, exploring 10, low or unknown 0 |
| Authority | 10 | Affirmative decision authority 10, otherwise 0 |
| Contact | 5 | Email or phone present 5, otherwise 0. Presence does not prove consent or ownership |

Nominal bands are Cold 0–39, Warm 40–74 and Hot 75–100. Hot requires a buying or consultation signal, otherwise cap at Warm. Explicit low intent without a consultation request overrides the band to Cold. Missing service, amount, currency, timeline, intent or contact defers classification for other leads. Select at most two questions in that order. One budget question covers amount and currency. Authority is optional. An unsupported service or a ceiling below a configured floor defers grade for human review. Size alone never proves suitability.

SERVICE_CATALOG is a comma-separated list of exact case-insensitive service names. Empty accepts any stated service provisionally. BUDGET_FLOORS is a JSON object mapping lower-case service names to currency codes and nonnegative integer minimums. Default {} awards no fit premium. There is no FX conversion.

## Evidence and overrides

Confidence starts at 1.0. Subtract 0.07 per missing item, 0.04 per interpreted quote, 0.22 per ambiguity and 0.10 per invalid response. Clamp at zero and round to two decimals. Contradictions or safety risks zero it. This is a transparent heuristic, not a probability. Unsupported quotes or amounts fail validation. Identity conflicts bypass extraction. Low confidence below 0.55, ambiguities and conflicts override customer proposals with review. Opt-out takes priority. No outbound action is executed.

A documented synthetic example with urgent timing, buying intent, decision authority, service, contact and stated INR budget earns 20 + 15 + 20 + 20 + 10 + 5 = 90. A website request with only intent and contact earns 45 provisional points, no grade and questions about budget and timing.
