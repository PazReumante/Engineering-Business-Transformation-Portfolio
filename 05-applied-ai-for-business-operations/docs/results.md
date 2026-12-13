# Results at a glance: exception prioritisation

**Evidence label:** prototype on synthetic data. Nothing here describes a real operation. Spanish version: [results.es.md](results.es.md). Full method and limits: [model card](model-card.md).

## The question

An operations team receives a stream of exceptions. Which ones should a person look at first, so that critical cases are not missed and reviewers are not flooded?

## What the comparison shows

Test set: 1,202 synthetic exceptions, 45 of them critical (seed 42). Every candidate was tuned on separate data and scored on this set once.

| Candidate | Critical cases caught (of 45) | Exceptions sent to a reviewer | Of those, false alarms |
|---|---|---|---|
| Never flag anything | 0 | 0 | 0 |
| Severity score only (severity ≥ 4) | 39 | 195 | 156 |
| **Written protocol as transparent rules (chosen)** | **35** | **57** | **22** |
| Logistic regression model | 35 | 64 | 29 |

```mermaid
xychart-beta
    title "Exceptions sent to a reviewer (test set of 1,202)"
    x-axis ["Severity only", "Rules (chosen)", "ML model"]
    y-axis "Exceptions" 0 --> 200
    bar [195, 57, 64]
```

```mermaid
xychart-beta
    title "Critical cases caught (of 45)"
    x-axis ["Severity only", "Rules (chosen)", "ML model"]
    y-axis "Cases" 0 --> 45
    bar [39, 35, 35]
```

## The decision and why

- **The transparent rules are kept.** The model catches the same 35 critical cases but sends 7 more false alarms to reviewers. The selection rule was fixed before looking at the results: the model replaces the rules only if it catches more critical cases without losing more than 0.05 of precision.
- **Severity alone catches 4 more critical cases but sends 3.4 times as many exceptions to a person** (195 against 57). That workload trade-off is a business decision, not a modelling one, so it is shown rather than hidden.
- **10 critical cases are still missed by both rules and model.** This is why a person always reviews and decides; the tool only proposes an order.

## What this demonstrates

- Starting from a baseline that a business already understands, and only adding machine learning if it beats that baseline.
- Splitting data before any fitting, tuning on validation and using the test set once.
- Reporting a negative result: here the model did not earn its place.

## Reproduce

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate --seed 42
```

The command prints the confusion counts behind every number on this page (`tp`, `false_positives`, `false_negatives`).
