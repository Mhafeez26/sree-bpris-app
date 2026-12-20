# Rule trace JSON (SREE-13)

One JSON document per scored risk, stored in `risk_scores.rule_trace`. Schema: `docs/rule_trace_schema.json` (version 1.0).

Example:

```json
{
  "schema_version": "1.0",
  "risk_key": "cash_flow_timing",
  "inputs": {"question_key": "cash_flow_timing", "answer_value": 2, "answer_label": "Under 30 days"},
  "ratings": {"severity": 5, "likelihood": 5, "hiddenness": 2},
  "formula": "100 x ((S x L x H)^(1/3) - 1) / 4",
  "rule_score": 67,
  "level": "High",
  "reasons": ["You answered: \"Under 30 days\".", "Likelihood 5/5 ...", "Rule score = ... = 67."]
}
```

Rules: the scoring engine is the only writer; ML scoring, advice and chat only read it. Changing the schema means a new
`schema_version`. Old rows (before migration `m002_rule_trace`) have `rule_trace = NULL`; the risk detail page then shows `reasons`.
