# Results at a glance: follow-up order for unpaid fines

**Evidence label:** rebuilt on public data. Spanish version: [results.es.md](results.es.md). Full method and limits: [model card](model-card.md).

## The question

A fine has been mailed and nobody has paid it. A team can follow up only part of the queue. Which fines should a person take first, so that effort goes to the ones heading for credit collection?

## What the comparison shows

Test year: 8,422 mailed, unpaid fines created in 2009, of which 4,762 (56.5 %) ended in credit collection. Both candidates learned from 2000-2007 and were scored on this year once.

| Candidate | Collection-bound fines in the first 842 of the list (10 %) | Share |
|---|---|---|
| No order (expected count at the year's share) | 476 | 56.5 % |
| **Highest amount first (chosen)** | **581** | **69.0 %** |
| Logistic regression model | 522 | 62.0 % |

```mermaid
xychart-beta
    title "Collection-bound fines in the first 842 of the list (test year 2009)"
    x-axis ["No order", "Amount rule (chosen)", "ML model"]
    y-axis "Fines" 0 --> 700
    bar [476, 581, 522]
```

## The decision and why

- **The amount rule is kept.** It places more collection-bound fines at the top of the list than the model, at 10, 20 and 30 % of the queue, and on the whole list (AUC 0.535 against 0.526). The selection rule was fixed before looking at the test year: the model replaces the rule only if it is better beyond the bootstrap interval, and it is not.
- **The model learned patterns that did not last.** On 2008 it scored below a random order (AUC 0.476). This is why the split follows time: a random split would have mixed years and hidden it.
- **Neither ordering separates the outcomes strongly.** What the system knows on the mailing date says little about whether a person will pay. The gain is real but modest: 105 more collection-bound fines in the first 842 than an unordered list would hold.

## What this demonstrates

- Starting from a rule a business already understands, and only adding machine learning if it beats that rule.
- Splitting by time before any fitting, so the test year is truly later than the training years.
- Reporting a negative result on real data: here the model did not earn its place, and the case says why.

## Reproduce

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate
```

The command prints every number on this page.
