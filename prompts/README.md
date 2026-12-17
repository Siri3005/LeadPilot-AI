# Extraction prompt pack

Use PROMPT_VERSION=v1 or v2. Both pairs of system.txt and user.txt run through app.agents.extraction.prompt with a JSON context substituted for {context}. [schema.json](schema.json) is generated from Extraction.model_json_schema() and checked by tests. The same schema is sent to Gemini for either version. Evaluate each prompt on independent examples or direct provider calls. The CRM returns the immutable result for an already processed snapshot even if the version changes.

- v1 establishes structured fields, direct quotes, unknowns and trust boundaries.
- v2 adds correction handling, evidence alignment, budget bounds, redaction, English and Hinglish examples, ambiguous information and hostile instructions.
- Supported currency codes are INR, USD, EUR, GBP, CAD, AED, AUD, SGD and JPY. Currency is never derived from geography. Use whole units. Numeric quote validation recognizes digits, Indian comma grouping, k and lakh/lac. A fixed amount can support two identical bounds. Unsupported expressions can require review.
- The provider receives up to eight chronological messages and selected prior facts. It cannot change verified contact records. The model may omit evidence, misread idioms or associate real quotes with the wrong meaning. Literal quote checks do not prove semantic truth. No comparative accuracy or calibration claim is made.

Use synthetic conversations only. Never include secrets in a prompt or fixture.

## Follow-up v1

[Follow-up selection](follow_up/v1.txt) uses the Choice schema in backend/app/services/communication.py. The model can choose only a greeting and a question code. Deterministic rendering uses an approved service phrase, a step-specific opening and the approved question. Free text from the customer or model cannot become a commercial promise. The narrow vocabulary trades breadth for auditability.

## Phase 5 comparison

[Paired evaluation](../evaluation/reports/paired-01/report.md) uses the same Gemini model, response schema, literal evidence validator, repair suffix, deterministic scorer and routing graph for both versions. Prompt hashes are in the [run manifest](../evaluation/results/paired-01/manifest.json). Each transcript starts in a fresh repository to avoid cached results. Neither version saw benchmark labels. The additional V2 instructions consume more prompt tokens. No production prompt or default changed during evaluation. Use new development examples for any subsequent variant and reserve a fresh test split.
