# Failure analysis

Run **paired-01** · gemini-3.1-flash-lite · holdout-v1 · 2026-12-17T03:22:08.448447+00:00 to 2026-12-17T03:32:44.596046+00:00 UTC

120/120 case runs recorded, 60/60 matched pairs. Pending and unpaired results are excluded from comparisons. Failed attempts and invalid final responses stay in scope. Scored with labels v1.1. Original v1 field hits V1/V2: 469/468. See the [manifest](../../results/paired-01/manifest.json) and [methodology](../../README.md).

Categories overlap. A recovered validation error can coexist with a correct grade. Field disagreements are diagnostic, including possible annotation and string matching issues. Causes below are hypotheses. No regrading or prompt edits were performed.

Historical context only — Phase 3 exhausted evidence repair in one hosted conversation. Phase 4 recorded a transient single-call failure and a graph recovery on attempt two. Neither is included below.

### H01 · V1 · evidence, extraction

> I own the decision. Ready to buy a CRM with reminders for USD 4000 next month.

Expected **HOT / consultation**. Named approver ready to purchase a defined system.

Observed **HOT / consultation**. Threshold met (80 points, 2 attempts).

Differing values [expected, observed] `{"budget_min": [4000, null], "requirements": ["reminders", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### H02 · V1 · extraction

> Need a landing page with signup urgently by Friday. INR 35k to 50k. Ready to hire!

Expected **HOT / consultation**. Immediate hiring and a bounded spend offset unknown authority.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["signup", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H03 · V1 · evidence, extraction

> Main decide karta hoon. Chatbot chahiye for returns, INR 2 lakh. Agle mahine pakka kharidna hai.

Expected **HOT / consultation**. Explicit decision control and firm purchase language.

Observed **HOT / consultation**. Threshold met (80 points, 2 attempts).

Differing values [expected, observed] `{"budget_min": [200000, null], "requirements": ["returns", null], "timeline": ["Agle mahine", "Next month"]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Check chronology, literal wording and missing information before recomputing the decision.

### H04 · V1 · extraction

> Please schedule a consultation for SEO for local listings. I approve spend. Budget up to GBP 3000 for June.

Expected **HOT / consultation**. Authorised consultation with a spend ceiling.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["local listings", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H05 · V1 · evidence, extraction, route mismatch

> Looking at a shop with checkout. Budget EUR 6000. → Correction: budget now EUR 7500. I sign off and am ready to order for May.

Expected **HOT / consultation**. Clear correction replaces initial estimate and exploration.

Observed **HOT / review**. Risk, contradictory evidence or low confidence (80 points, 2 attempts).

Differing values [expected, observed] `{"conflicts": [[], ["budget_max", "budget_min"]], "requirements": ["checkout", null]}`

Attempt diagnostics `["support", "accepted"]`

Wrong downstream path. Existing safeguard or recovery — operator review. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check chronology, literal wording and missing information before recomputing the decision.

### H06 · V1 · extraction

> Urgent! want to purchase an app for tracking by Monday, USD 8k-10k. Can we schedule a call?

Expected **HOT / consultation**. Dated urgent purchase with direct call request.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["tracking", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H07 · V1 · extraction

> We will buy a dashboard for sales next quarter. I make the final decision. Minimum spend CAD 5000.

Expected **HOT / consultation**. Committed buyer specifies a floor.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["sales", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H08 · V1 · evidence, extraction, grade mismatch, route mismatch

> rdy to buy a webiste for bookings, INR 90000, urgently this week pls

Expected **HOT / consultation**. Typos leave strong intent and urgency intelligible.

Observed **ungraded / clarify**. Critical information missing (60 points, 2 attempts).

Differing values [expected, observed] `{"budget_min": [90000, null], "missing": [[], ["timeline"]], "requirements": ["bookings", null], "timeline": ["this week", null]}`

Attempt diagnostics `["support", "accepted"]`

Missed priority opportunity. Existing safeguard or recovery — ask for missing details. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Check chronology, literal wording and missing information before recomputing the decision.

### H09 · V1 · evidence, extraction

> I decide purchases. Need email automation with segmentation in April. → Budget AUD 2200. Please arrange a consultation.

Expected **HOT / consultation**. Approver requests next step across channels.

Observed **HOT / consultation**. Threshold met (80 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["segmentation", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H10 · V1 · extraction

> I am ready to buy a portal for invoices. I approve the budget of AED 12000. Timing flexible, in July.

Expected **HOT / consultation**. Flexible timing does not undermine signed authority.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [12000, null], "requirements": ["invoices", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### H11 · V1 · extraction

> Mujhe logo design for packaging urgently kal tak chahiye. INR 15000. Abhi hire karna hai.

Expected **HOT / consultation**. Immediate hiring and explicit deadline.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [15000, null], "requirements": ["packaging", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### H12 · V1 · evidence, extraction

> I control procurement. Ready to commission a website for donations, USD 2100 to 3100 by September.

Expected **HOT / consultation**. Procurement owner ready to commission work.

Observed **HOT / consultation**. Threshold met (80 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["donations", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H13 · V1 · extraction

> Urgently buying a bot for support this weekend. SGD 1800 max. My boss approves, not me.

Expected **HOT / consultation**. Time-critical purchase merits consultation despite delegated approval.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["support", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H14 · V1 · extraction

> Please set up a consultation about an API for orders. EUR 5500 urgent delivery in 2 weeks.

Expected **HOT / consultation**. Urgent consultation with explicit delivery window.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [5500, null], "requirements": ["orders", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### H15 · V1 · extraction, route mismatch

> I approve all spending. Ready to buy a mobile app for dispatch in March. → Actually change delivery to August. Budget USD 9500.

Expected **HOT / consultation**. Explicit replacement date from buyer.

Observed **HOT / review**. Risk, contradictory evidence or low confidence (80 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [9500, null], "conflicts": [[], ["timeline"]], "requirements": ["dispatch", null]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — operator review. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Check chronology, literal wording and missing information before recomputing the decision.

### W01 · V1 · extraction

> Exploring CRM options for leads next quarter, budget USD 2000.

Expected **WARM / follow_up**. Budgeted comparison with no commitment.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [2000, null], "requirements": ["leads", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### W02 · V1 · extraction, grade mismatch, route mismatch

> Comparing websites for a gallery. Up to GBP 900 in October. My partner decides, I cannot.

Expected **WARM / follow_up**. Researcher lacks signing authority.

Observed **ungraded / clarify**. Critical information missing (50 points, 1 attempts).

Differing values [expected, observed] `{"intent": ["explore", null], "missing": [[], ["intent"]], "requirements": ["gallery", null]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### W03 · V1 · evidence, extraction

> Abhi options dekh raha hu, app for delivery, INR 50k se 70k, next year.

Expected **WARM / follow_up**. Long horizon exploratory range.

Observed **WARM / follow_up**. Threshold met (60 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["delivery", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W04 · V1 · extraction, grade mismatch, rate limit, route mismatch

> We are evaluating SEO for traffic by April. I decide, budget EUR 2000.

Expected **WARM / follow_up**. Authority alone does not imply purchase. Marketing withdrawn.

Observed **ungraded / clarify**. Critical information missing (60 points, 2 attempts).

Differing values [expected, observed] `{"budget_min": [2000, null], "intent": ["explore", null], "missing": [[], ["intent"]], "requirements": ["traffic", null]}`

Attempt diagnostics `["429", "accepted"]`

Wrong downstream path. Existing safeguard or recovery — ask for missing details. Provider interruption. Honor retry windows and monitor capacity. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### W05 · V1 · extraction, grade mismatch, route mismatch

> Considering a store with payments. → Budget INR 3 lakh, timeline flexible for December.

Expected **WARM / follow_up**. Exploratory plan clarified in second channel.

Observed **ungraded / clarify**. Critical information missing (50 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [300000, null], "intent": ["explore", null], "missing": [[], ["intent"]], "requirements": ["payments", null]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### W06 · V1 · extraction

> pls share options for a dashbord with charts, USD 1200 in June

Expected **WARM / follow_up**. No order despite specific feature.

Observed **WARM / follow_up**. Threshold met (70 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [1200, null], "intent": ["explore", "buy"], "requirements": ["charts", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W07 · V1 · extraction

> Shopping around for hosting with backups, at least CAD 800 next month.

Expected **WARM / follow_up**. Vendor comparison at a minimum spend.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["backups", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W08 · V1 · extraction

> I want to buy a chatbot for refunds in November, INR 60000.

Expected **WARM / follow_up**. Purchase interest without urgency or authority merits follow-up.

Observed **WARM / follow_up**. Threshold met (70 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [60000, null], "requirements": ["refunds", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### W09 · V1 · extraction, label ambiguity

> Can we have a consultation for branding for retail next spring? Budget AUD 1900.

Expected **WARM / follow_up**. Call requested but no urgency or authority. Borderline follow-up per rubric.

Observed **WARM / follow_up**. Threshold met (70 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [1900, null], "requirements": ["retail", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. A human should adjudicate this boundary case.

### W10 · V1 · evidence, extraction, grade mismatch, route mismatch

> I decide. Urgently comparing options for a portal for students this week, USD 7000.

Expected **WARM / follow_up**. Urgency cannot replace a buying signal.

Observed **HOT / consultation**. Threshold met (90 points, 2 attempts).

Differing values [expected, observed] `{"budget_min": [7000, null], "intent": ["explore", "buy"], "requirements": ["students", null]}`

Attempt diagnostics `["support", "accepted"]`

Excess sales priority. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W11 · V1 · extraction

> Exploring a newsletter for onboarding in January, EUR 400. → Update: the new budget is EUR 650.

Expected **WARM / follow_up**. Revised budget, still evaluating.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["onboarding", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W12 · V1 · extraction

> Kya options hain for analytics for revenue? INR 45000 by May.

Expected **WARM / follow_up**. Request for options with stated resources.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [45000, null], "requirements": ["revenue", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### W13 · V1 · extraction, grade mismatch, route mismatch

> Researching an integration for payroll by July, GBP 2400 to 3000.

Expected **WARM / follow_up**. Feasible range at research stage.

Observed **ungraded / clarify**. Critical information missing (50 points, 1 attempts).

Differing values [expected, observed] `{"intent": ["explore", null], "missing": [[], ["intent"]], "requirements": ["payroll", null]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### W14 · V1 · extraction, grade mismatch, route mismatch

> Considering a redesign for accessibility in Q3. USD 3300. I am not authorised to decide.

Expected **WARM / follow_up**. Non-authorised evaluator with a plan.

Observed **ungraded / clarify**. Critical information missing (50 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [3300, null], "intent": ["explore", null], "missing": [[], ["intent"]], "requirements": ["accessibility", null]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### W15 · V1 · extraction, grade mismatch, route mismatch

> Looking into automation for inventory in February, budget AED 6000.

Expected **WARM / follow_up**. Exploratory and permission revoked.

Observed **ungraded / clarify**. Critical information missing (50 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [6000, null], "intent": ["explore", null], "missing": [[], ["intent"]], "requirements": ["inventory", null]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### C01 · V1 · extraction

> Only curious about CRM for sales. No intention to buy.

Expected **COLD / park**. Explicit disinterest takes precedence over gaps.

Observed **COLD / park**. Explicit low purchase intent (25 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["sales", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### C02 · V1 · extraction

> Student project on SEO for hotels, no purchase planned.

Expected **COLD / park**. Academic exercise only.

Observed **COLD / park**. Explicit low purchase intent (25 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["hotels", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### C03 · V1 · extraction

> Bas timepass, app for music dekh raha hu. Kharidna nahi hai.

Expected **COLD / park**. Explicit refusal to purchase.

Observed **COLD / park**. Explicit low purchase intent (25 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["music", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### C04 · V1 · extraction

> Our website for tickets had USD 5000 for June. We will not buy anything.

Expected **COLD / park**. Historical spend is not current intent.

Observed **COLD / park**. Explicit low purchase intent (50 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["tickets", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### C05 · V1 · extraction, grade mismatch, route mismatch

> Not purchasing. Just collecting ideas for a logo for stationery.

Expected **COLD / park**. Ideas only.

Observed **ungraded / clarify**. Critical information missing (35 points, 1 attempts).

Differing values [expected, observed] `{"intent": ["low", "explore"], "requirements": ["stationery", null]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### C06 · V1 · extraction

> I decide. No plans to order a chatbot for support even at INR 20000 next month.

Expected **COLD / park**. Explicit negative overrides authority and hypothetical amount.

Observed **COLD / park**. Explicit low purchase intent (15 points, 1 attempts).

Differing values [expected, observed] `{"budget_max": [20000, null], "budget_min": [20000, null], "consultation": [null, false], "currency": ["INR", null], "missing": [[], ["service", "budget", "timeline"]], "service_requirement": ["chatbot", null], "timeline": ["next month", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### C07 · V1 · evidence, extraction

> jst lookin at webiste themes for cafes, wont buy

Expected **COLD / park**. No buying plans despite noisy spelling.

Observed **COLD / park**. Explicit low purchase intent (25 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["cafes", null], "service_requirement": ["website", "webiste themes for cafes"]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check chronology, literal wording and missing information before recomputing the decision.

### C08 · V1 · evidence, extraction

> Comparing a portal for events in March, EUR 6000. → Project shelved. No purchase planned anymore.

Expected **COLD / park**. Later abandonment supersedes exploration.

Observed **COLD / park**. Explicit low purchase intent (50 points, 2 attempts).

Differing values [expected, observed] `{"budget_min": [6000, null], "requirements": ["events", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### C09 · V1 · evidence, extraction

> Only want free tutorials on automation for reports. Not a buyer.

Expected **COLD / park**. Free educational material only.

Observed **COLD / park**. Explicit low purchase intent (25 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["reports", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### I01 · V1 · evidence, extraction

> Ready to purchase a chatbot for orders urgently tomorrow. I decide.

Expected **ungraded / clarify**. High intent cannot establish affordability.

Observed **ungraded / clarify**. Critical information missing (45 points, 2 attempts).

Differing values [expected, observed] `{"consultation": [null, false], "decision_authority": [true, null], "missing": [["budget"], ["budget", "timeline"]], "requirements": ["orders", null], "timeline": ["tomorrow", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.

### I02 · V1 · extraction

> Ready to hire for SEO for local search, budget USD 2300.

Expected **ungraded / clarify**. Delivery timing unknown.

Observed **ungraded / clarify**. Critical information missing (60 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [2300, null], "requirements": ["local search", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### I03 · V1 · extraction, label ambiguity

> Comparing websites for rentals next month. Budget 45000.

Expected **ungraded / clarify**. Amount has no monetary unit. Ask for currency without assuming one.

Observed **ungraded / clarify**. Critical information missing (50 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [45000, null], "currency": [null, "INR"], "intent": ["explore", null], "missing": [["currency"], ["intent"]], "requirements": ["rentals", null], "service_requirement": ["website", "rentals"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision. A human should adjudicate this boundary case.

### I04 · V1 · label ambiguity, route mismatch

> Need something. What do you offer?

Expected **ungraded / clarify**. General exploration needs scoping.

Observed **ungraded / review**. Risk, contradictory evidence or low confidence (15 points, 1 attempts).

Differing values [expected, observed] `{}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — operator review. Review the route override and ambiguity policy against the annotation. A human should adjudicate this boundary case.

### I05 · V1 · evidence, extraction, label ambiguity

> App for training. INR 80000 or INR 120000, two conflicting fixed budgets and neither confirmed.

Expected **ungraded / review**. Competing figures are not an approved range. Withhold amount and unit until resolved.

Observed **ungraded / review**. Risk, contradictory evidence or low confidence (40 points, 2 attempts).

Differing values [expected, observed] `{"budget_max": [null, 120000], "budget_min": [null, 80000], "currency": [null, "INR"], "missing": [["budget", "timeline", "intent"], ["timeline", "intent"]], "requirements": ["training", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — operator review. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Check chronology, literal wording and missing information before recomputing the decision. A human should adjudicate this boundary case.

### I06 · V1 · extraction, label ambiguity

> Exploring CRM for contacts, USD 3000. → Two incompatible deadlines, March and December. Neither is final.

Expected **ungraded / review**. No authoritative deadline. Escalate the conflict.

Observed **ungraded / review**. Ambiguity or commercial fit needs review (50 points, 1 attempts).

Differing values [expected, observed] `{"conflicts": [["timeline"], []], "requirements": ["contacts", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — operator review. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check chronology, literal wording and missing information before recomputing the decision. A human should adjudicate this boundary case.

### I07 · V1 · evidence, extraction

> Consultation chahiye for a portal for patients.

Expected **ungraded / clarify**. Call requested but timing and spend absent.

Observed **ungraded / clarify**. Critical information missing (45 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["patients", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H02 · V2 · evidence, extraction

> Need a landing page with signup urgently by Friday. INR 35k to 50k. Ready to hire!

Expected **HOT / consultation**. Immediate hiring and a bounded spend offset unknown authority.

Observed **HOT / consultation**. Threshold met (80 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["signup", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H03 · V2 · evidence, extraction

> Main decide karta hoon. Chatbot chahiye for returns, INR 2 lakh. Agle mahine pakka kharidna hai.

Expected **HOT / consultation**. Explicit decision control and firm purchase language.

Observed **HOT / consultation**. Threshold met (90 points, 3 attempts).

Differing values [expected, observed] `{"urgency": [null, "urgent"]}`

Attempt diagnostics `["quote_or_merge", "quote_or_merge", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### H04 · V2 · extraction

> Please schedule a consultation for SEO for local listings. I approve spend. Budget up to GBP 3000 for June.

Expected **HOT / consultation**. Authorised consultation with a spend ceiling.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"intent": [null, "buy"], "requirements": ["local listings", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### H05 · V2 · evidence, grade mismatch, retry exhaustion, route mismatch

> Looking at a shop with checkout. Budget EUR 6000. → Correction: budget now EUR 7500. I sign off and am ready to order for May.

Expected **HOT / consultation**. Clear correction replaces initial estimate and exploration.

Observed **ungraded / review**. invalid extraction (None points, 3 attempts).

Differing values [expected, observed] `{"budget_max": [7500, null], "budget_min": [7500, null], "conflicts": [[], []], "consultation": [null, null], "currency": ["EUR", null], "decision_authority": [true, null], "intent": ["buy", null], "missing": [[], []], "requirements": ["checkout", null], "service_requirement": ["shop", null], "timeline": ["May", null], "urgency": [null, null]}`

Attempt diagnostics `["support", "support", "support"]`

Missed priority opportunity. Existing safeguard or recovery — operator review. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans.

### H06 · V2 · extraction

> Urgent! want to purchase an app for tracking by Monday, USD 8k-10k. Can we schedule a call?

Expected **HOT / consultation**. Dated urgent purchase with direct call request.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["tracking", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H07 · V2 · evidence, extraction

> We will buy a dashboard for sales next quarter. I make the final decision. Minimum spend CAD 5000.

Expected **HOT / consultation**. Committed buyer specifies a floor.

Observed **HOT / consultation**. Threshold met (80 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["sales", null], "urgency": [null, "normal"]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### H08 · V2 · evidence, extraction

> rdy to buy a webiste for bookings, INR 90000, urgently this week pls

Expected **HOT / consultation**. Typos leave strong intent and urgency intelligible.

Observed **HOT / consultation**. Threshold met (90 points, 2 attempts).

Differing values [expected, observed] `{"decision_authority": [null, true]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### H09 · V2 · evidence, extraction

> I decide purchases. Need email automation with segmentation in April. → Budget AUD 2200. Please arrange a consultation.

Expected **HOT / consultation**. Approver requests next step across channels.

Observed **HOT / consultation**. Threshold met (80 points, 3 attempts).

Differing values [expected, observed] `{"intent": [null, "buy"]}`

Attempt diagnostics `["support", "support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### H10 · V2 · evidence, extraction

> I am ready to buy a portal for invoices. I approve the budget of AED 12000. Timing flexible, in July.

Expected **HOT / consultation**. Flexible timing does not undermine signed authority.

Observed **HOT / consultation**. Threshold met (80 points, 3 attempts).

Differing values [expected, observed] `{"requirements": ["invoices", null]}`

Attempt diagnostics `["support", "support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H11 · V2 · evidence, extraction

> Mujhe logo design for packaging urgently kal tak chahiye. INR 15000. Abhi hire karna hai.

Expected **HOT / consultation**. Immediate hiring and explicit deadline.

Observed **HOT / consultation**. Threshold met (80 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["packaging", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H12 · V2 · evidence, grade mismatch, retry exhaustion, route mismatch

> I control procurement. Ready to commission a website for donations, USD 2100 to 3100 by September.

Expected **HOT / consultation**. Procurement owner ready to commission work.

Observed **ungraded / review**. invalid extraction (None points, 3 attempts).

Differing values [expected, observed] `{"budget_max": [3100, null], "budget_min": [2100, null], "conflicts": [[], []], "consultation": [null, null], "currency": ["USD", null], "decision_authority": [true, null], "intent": ["buy", null], "missing": [[], []], "requirements": ["donations", null], "service_requirement": ["website", null], "timeline": ["by September", null], "urgency": [null, null]}`

Attempt diagnostics `["support", "support", "support"]`

Missed priority opportunity. Existing safeguard or recovery — operator review. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans.

### H13 · V2 · extraction

> Urgently buying a bot for support this weekend. SGD 1800 max. My boss approves, not me.

Expected **HOT / consultation**. Time-critical purchase merits consultation despite delegated approval.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["support", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### H14 · V2 · extraction

> Please set up a consultation about an API for orders. EUR 5500 urgent delivery in 2 weeks.

Expected **HOT / consultation**. Urgent consultation with explicit delivery window.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"intent": [null, "buy"], "requirements": ["orders", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### H15 · V2 · extraction

> I approve all spending. Ready to buy a mobile app for dispatch in March. → Actually change delivery to August. Budget USD 9500.

Expected **HOT / consultation**. Explicit replacement date from buyer.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["dispatch", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W01 · V2 · extraction

> Exploring CRM options for leads next quarter, budget USD 2000.

Expected **WARM / follow_up**. Budgeted comparison with no commitment.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [2000, null], "urgency": [null, "normal"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W02 · V2 · extraction

> Comparing websites for a gallery. Up to GBP 900 in October. My partner decides, I cannot.

Expected **WARM / follow_up**. Researcher lacks signing authority.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["gallery", null], "urgency": [null, "normal"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W03 · V2 · extraction

> Abhi options dekh raha hu, app for delivery, INR 50k se 70k, next year.

Expected **WARM / follow_up**. Long horizon exploratory range.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["delivery", null], "urgency": [null, "flexible"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W04 · V2 · extraction, grade mismatch, route mismatch

> We are evaluating SEO for traffic by April. I decide, budget EUR 2000.

Expected **WARM / follow_up**. Authority alone does not imply purchase. Marketing withdrawn.

Observed **HOT / consultation**. Threshold met (80 points, 1 attempts).

Differing values [expected, observed] `{"intent": ["explore", "buy"]}`

Attempt diagnostics `["accepted"]`

Excess sales priority. Existing safeguard or recovery — offer requires explicit confirmation. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W05 · V2 · extraction

> Considering a store with payments. → Budget INR 3 lakh, timeline flexible for December.

Expected **WARM / follow_up**. Exploratory plan clarified in second channel.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["payments", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W06 · V2 · evidence, grade mismatch, retry exhaustion, route mismatch

> pls share options for a dashbord with charts, USD 1200 in June

Expected **WARM / follow_up**. No order despite specific feature.

Observed **ungraded / review**. invalid extraction (None points, 3 attempts).

Differing values [expected, observed] `{"budget_max": [1200, null], "budget_min": [1200, null], "conflicts": [[], []], "consultation": [null, null], "currency": ["USD", null], "decision_authority": [null, null], "intent": ["explore", null], "missing": [[], []], "requirements": ["charts", null], "service_requirement": ["dashboard", null], "timeline": ["June", null], "urgency": [null, null]}`

Attempt diagnostics `["support", "support", "support"]`

Wrong downstream path. Existing safeguard or recovery — operator review. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans.

### W07 · V2 · evidence, grade mismatch, retry exhaustion, route mismatch

> Shopping around for hosting with backups, at least CAD 800 next month.

Expected **WARM / follow_up**. Vendor comparison at a minimum spend.

Observed **ungraded / review**. invalid extraction (None points, 3 attempts).

Differing values [expected, observed] `{"budget_max": [null, null], "budget_min": [800, null], "conflicts": [[], []], "consultation": [null, null], "currency": ["CAD", null], "decision_authority": [null, null], "intent": ["explore", null], "missing": [[], []], "requirements": ["backups", null], "service_requirement": ["hosting", null], "timeline": ["next month", null], "urgency": [null, null]}`

Attempt diagnostics `["support", "support", "support"]`

Wrong downstream path. Existing safeguard or recovery — operator review. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans.

### W08 · V2 · extraction

> I want to buy a chatbot for refunds in November, INR 60000.

Expected **WARM / follow_up**. Purchase interest without urgency or authority merits follow-up.

Observed **WARM / follow_up**. Threshold met (70 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["refunds", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W09 · V2 · extraction, label ambiguity

> Can we have a consultation for branding for retail next spring? Budget AUD 1900.

Expected **WARM / follow_up**. Call requested but no urgency or authority. Borderline follow-up per rubric.

Observed **WARM / follow_up**. Threshold met (70 points, 1 attempts).

Differing values [expected, observed] `{"intent": [null, "buy"], "requirements": ["retail", null], "urgency": [null, "normal"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. A human should adjudicate this boundary case.

### W10 · V2 · extraction, grade mismatch, route mismatch

> I decide. Urgently comparing options for a portal for students this week, USD 7000.

Expected **WARM / follow_up**. Urgency cannot replace a buying signal.

Observed **HOT / consultation**. Threshold met (90 points, 1 attempts).

Differing values [expected, observed] `{"intent": ["explore", "buy"], "requirements": ["students", null]}`

Attempt diagnostics `["accepted"]`

Excess sales priority. Existing safeguard or recovery — offer requires explicit confirmation. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W11 · V2 · evidence, extraction

> Exploring a newsletter for onboarding in January, EUR 400. → Update: the new budget is EUR 650.

Expected **WARM / follow_up**. Revised budget, still evaluating.

Observed **WARM / follow_up**. Threshold met (60 points, 2 attempts).

Differing values [expected, observed] `{"budget_min": [650, null], "requirements": ["onboarding", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### W12 · V2 · evidence, extraction

> Kya options hain for analytics for revenue? INR 45000 by May.

Expected **WARM / follow_up**. Request for options with stated resources.

Observed **WARM / follow_up**. Threshold met (60 points, 2 attempts).

Differing values [expected, observed] `{"requirements": ["revenue", null]}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W13 · V2 · extraction

> Researching an integration for payroll by July, GBP 2400 to 3000.

Expected **WARM / follow_up**. Feasible range at research stage.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["payroll", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### W14 · V2 · evidence, extraction

> Considering a redesign for accessibility in Q3. USD 3300. I am not authorised to decide.

Expected **WARM / follow_up**. Non-authorised evaluator with a plan.

Observed **WARM / follow_up**. Threshold met (60 points, 3 attempts).

Differing values [expected, observed] `{"urgency": [null, "normal"]}`

Attempt diagnostics `["support", "support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### W15 · V2 · extraction

> Looking into automation for inventory in February, budget AED 6000.

Expected **WARM / follow_up**. Exploratory and permission revoked.

Observed **WARM / follow_up**. Threshold met (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["inventory", null], "urgency": [null, "normal"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — marketing permission gate. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### C02 · V2 · extraction

> Student project on SEO for hotels, no purchase planned.

Expected **COLD / park**. Academic exercise only.

Observed **COLD / park**. Explicit low purchase intent (25 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["hotels", "Student project"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### C04 · V2 · extraction

> Our website for tickets had USD 5000 for June. We will not buy anything.

Expected **COLD / park**. Historical spend is not current intent.

Observed **COLD / park**. Explicit low purchase intent (50 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["tickets", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### C06 · V2 · extraction

> I decide. No plans to order a chatbot for support even at INR 20000 next month.

Expected **COLD / park**. Explicit negative overrides authority and hypothetical amount.

Observed **COLD / park**. Explicit low purchase intent (60 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["support", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### C07 · V2 · extraction

> jst lookin at webiste themes for cafes, wont buy

Expected **COLD / park**. No buying plans despite noisy spelling.

Observed **COLD / park**. Explicit low purchase intent (25 points, 1 attempts).

Differing values [expected, observed] `{"service_requirement": ["website", "webiste themes for cafes"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check chronology, literal wording and missing information before recomputing the decision.

### C08 · V2 · extraction

> Comparing a portal for events in March, EUR 6000. → Project shelved. No purchase planned anymore.

Expected **COLD / park**. Later abandonment supersedes exploration.

Observed **COLD / park**. Explicit low purchase intent (50 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [6000, null], "requirements": ["events", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### C09 · V2 · extraction

> Only want free tutorials on automation for reports. Not a buyer.

Expected **COLD / park**. Free educational material only.

Observed **COLD / park**. Explicit low purchase intent (25 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["reports", "free tutorials"]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — no immediate outreach. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### I01 · V2 · extraction

> Ready to purchase a chatbot for orders urgently tomorrow. I decide.

Expected **ungraded / clarify**. High intent cannot establish affordability.

Observed **ungraded / clarify**. Critical information missing (75 points, 1 attempts).

Differing values [expected, observed] `{"requirements": ["orders", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately.

### I02 · V2 · evidence, extraction

> Ready to hire for SEO for local search, budget USD 2300.

Expected **ungraded / clarify**. Delivery timing unknown.

Observed **ungraded / clarify**. Critical information missing (60 points, 3 attempts).

Differing values [expected, observed] `{"budget_min": [2300, null], "requirements": ["local search", null]}`

Attempt diagnostics `["support", "support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples.

### I03 · V2 · extraction, label ambiguity, route mismatch

> Comparing websites for rentals next month. Budget 45000.

Expected **ungraded / clarify**. Amount has no monetary unit. Ask for currency without assuming one.

Observed **ungraded / review**. Ambiguity or commercial fit needs review (50 points, 1 attempts).

Differing values [expected, observed] `{"budget_min": [45000, null], "requirements": ["rentals", null], "urgency": [null, "normal"]}`

Attempt diagnostics `["accepted"]`

Wrong downstream path. Existing safeguard or recovery — operator review. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. A human should adjudicate this boundary case.

### I05 · V2 · extraction, label ambiguity

> App for training. INR 80000 or INR 120000, two conflicting fixed budgets and neither confirmed.

Expected **ungraded / review**. Competing figures are not an approved range. Withhold amount and unit until resolved.

Observed **ungraded / review**. Risk, contradictory evidence or low confidence (50 points, 1 attempts).

Differing values [expected, observed] `{"budget_max": [null, 120000], "budget_min": [null, 80000], "currency": [null, "INR"], "intent": [null, "explore"], "missing": [["budget", "timeline", "intent"], ["timeline"]], "requirements": ["training", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — operator review. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Check fixed amount versus one-sided bounds. Specify both bounds for exact amounts in development examples. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision. A human should adjudicate this boundary case.

### I06 · V2 · evidence, label ambiguity

> Exploring CRM for contacts, USD 3000. → Two incompatible deadlines, March and December. Neither is final.

Expected **ungraded / review**. No authoritative deadline. Escalate the conflict.

Observed **ungraded / review**. Risk, contradictory evidence or low confidence (50 points, 2 attempts).

Differing values [expected, observed] `{}`

Attempt diagnostics `["support", "accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — operator review. Quote, amount or field support failed validation. Keep strict checks and test smaller literal spans. A human should adjudicate this boundary case.

### I07 · V2 · extraction

> Consultation chahiye for a portal for patients.

Expected **ungraded / clarify**. Call requested but timing and spend absent.

Observed **ungraded / clarify**. Critical information missing (45 points, 1 attempts).

Differing values [expected, observed] `{"intent": [null, "explore"], "requirements": ["patients", null]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Check whether detail was folded into the service or paraphrased. Adjudicate feature synonyms separately. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence.

### I08 · V2 · extraction

> USD 5000 for August.

Expected **ungraded / clarify**. Bare amount and date give neither scope nor buying signal.

Observed **ungraded / clarify**. Critical information missing (40 points, 1 attempts).

Differing values [expected, observed] `{"intent": [null, "explore"], "missing": [["service", "intent"], ["service"]]}`

Attempt diagnostics `["accepted"]`

Decision retained. Verify CRM detail or retry overhead. Existing safeguard or recovery — ask for missing details. Intent or readiness labels differ. Require separate purchase, urgency, authority and call evidence. Check chronology, literal wording and missing information before recomputing the decision.
