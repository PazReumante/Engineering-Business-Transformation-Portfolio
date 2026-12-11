# Model card: operational exception prioritisation

**Evidence label:** prototype on synthetic data (not used in operation). Spanish version: [model-card.es.md](model-card.es.md).

## Purpose and use

Propose which operational exceptions a human should look at first. Output is a proposal with reasons; **a person always reviews and decides**. No automatic action is taken.

## Candidates

1. `majority`: never critical (reference).
2. `severity_only`: critical if severity >= 4 (reference).
3. `protocol_rules` (**baseline**): the written protocol, transparent rules with reasons (`baseline.py`).
4. `logistic_model`: logistic regression in pure Python (`model.py`), 6 type indicators plus 4 numeric features.

## Method

- Split 60/20/20 (train/validation/test), stratified, **before** any scaling or fitting. Scaling statistics come from train only.
- The model decision threshold is tuned on validation (F2, recall-weighted). Test is used once for reporting.
- Primary metric: recall of the critical class; reported with precision, false positives and a 95 % bootstrap interval of recall.
- Selection rule fixed before looking at results: the model replaces the baseline only if its test recall is higher **and** its precision is not more than 0.05 lower. Otherwise the baseline is used.

## Results (seed 42, 6000 rows, test = 1202 rows, 45 critical)

| Candidate | Recall | Precision | False positives | False negatives |
|---|---|---|---|---|
| majority | 0.000 | 0.000 | 0 | 45 |
| severity_only | 0.867 | 0.200 | 156 | 6 |
| **protocol_rules (baseline)** | 0.778 | 0.614 | 22 | 10 |
| logistic_model | 0.778 | 0.547 | 29 | 10 |

Recall 95 % interval: baseline 0.64-0.91, model 0.64-0.89.

**Decision: the baseline is used.** The model ties on recall and has lower precision (more false positives). `severity_only` reaches higher recall but with 156 false positives (precision 0.20), so it is not chosen.

## Limitations

- Synthetic data: the label comes from the baseline's own rule family, so the baseline is favoured. The result says nothing about real operations.
- 45 critical cases in test: intervals are wide; small differences are not significant.
- Missed critical cases (10) show why human review stays mandatory.
- Single seed reported; the command accepts other seeds.

## Reproduce

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate --seed 42
python -m pytest tests
```
