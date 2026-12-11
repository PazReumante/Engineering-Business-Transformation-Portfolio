# Data card: synthetic operational exceptions

**Evidence label:** simulation (100 % synthetic data generated from scratch; no claim about any real system). Spanish version: [data-card.es.md](data-card.es.md).

## Summary

One row is one operational exception (incident). Rows are produced by `src/ai_ops/dataset.py` from a fixed seed (default 42, 6000 rows). No data file is committed: regenerate it with the command below.

## Fields

| Field | Type | Generation |
|---|---|---|
| `incident_id` | string `SYN-nnnnn` | sequential, marks the row as synthetic |
| `incident_type` | one of 6 generic types | uniform |
| `age_days` | int 0-60 | exponential, mean 6 days |
| `severity` | int 1-5 | weights 30/28/24/13/5 |
| `completeness` | float 0-1 | Beta(5,2), rounded to 2 decimals |
| `dependency_count` | int 0-6 | exponential, mean 1.2 |
| `critical` | 0/1 | label, see below |
| `synthetic` | bool | always `true` |

## Label and justified noise

The label comes from a written protocol (`protocol_score`): points for severity (0/0/1/2/4), age (>=7 days: 1, >=14: 2), dependants (>=1: 1, >=3: 2) and completeness below 0.5 (1). A case is critical when the score plus noise reaches 5. The noise is Gaussian (standard deviation 0.8 points) and models two reviewers disagreeing near the threshold. It is added to the score, not to the label, so only borderline cases change. About 4 % of rows are critical.

## Known limitations

- The label is derived from the same rule family as the baseline, so the baseline is favoured by construction. Results do not show how rules or models would perform on real operations.
- Distributions, weights and the 4 % prevalence are assumptions, not measurements.
- Independent features; no time ordering, no seasonality.

## Privacy

No real company, site, entity or person is named or modelled. No private original was used.

## Regenerate

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate --n 6000 --seed 42
```
