# Model card: follow-up order for unpaid fines

**Evidence label:** rebuilt on public data (not used in operation). Spanish version: [model-card.es.md](model-card.es.md).

## Purpose and use

Propose the order in which a person follows up mailed, unpaid fines, so that the ones heading for credit collection come first. Output is an ordered list with reasons; **a person always reviews and decides** how far down the list to go. No automatic action is taken.

## Candidates

1. `amount_rule` (**baseline**): highest amount first, with the amount shown as the reason (`baseline.py`).
2. `logistic_model`: logistic regression in pure Python (`model.py`) on amount and postal expense (as log of euros), licence points, days to mailing, vehicle class and the ten most frequent legal articles of the training years.

## Method

- Split by the year the fine was created, **before** any fitting: train 2000-2007, validation 2008, test 2009. Scaling statistics and the list of articles come from train only.
- Validation is read for a first check; test is scored once, for reporting.
- Primary metric: area under the ROC curve (AUC), the chance that a fine which ended in collection is placed above one that did not. Also reported: the share of collection-bound fines in the first 10, 20 and 30 % of the list.
- Selection rule fixed before looking at the test year: the model replaces the rule only if the 95 % bootstrap interval of AUC(model) minus AUC(rule) lies above zero (200 resamples, seed 42).

## Results (test year 2009: 8,422 fines, 4,762 ended in collection)

| Candidate | AUC | Collection-bound in first 10 % (842) | First 20 % (1,684) | First 30 % (2,526) |
|---|---|---|---|---|
| **amount_rule (baseline)** | 0.535 | 581 (69.0 %) | 1,090 (64.7 %) | 1,574 (62.3 %) |
| logistic_model | 0.526 | 522 (62.0 %) | 1,007 (59.8 %) | 1,489 (58.9 %) |
| No order (share in the whole year) | 0.500 | 56.5 % | 56.5 % | 56.5 % |

AUC(model) minus AUC(rule), 95 % interval: -0.022 to 0.004. On validation (2008) the rule scores 0.524 and the model 0.476.

**Decision: the rule is used.** The interval includes zero and leans below it, and the model also falls behind on validation: what it learned from 2000-2007 does not carry over to the following years.

## What the result means

- Following up the highest amounts first raises the share of collection-bound fines in the first tenth of the list from 56.5 % to 69.0 %. It is a modest gain, and it comes from a rule anyone can read.
- AUC near 0.5 for both says that what the system knows on the mailing date separates the two outcomes only weakly. Whether an offender pays depends on things the log does not record.

## Limitations

- One administration, one decade, one test year.
- Up to about 2 % of the 2009 outcomes may fall after the log closes (see the [data card](data-card.md)).
- The list only orders the work. A person still decides which fines to follow up and how.

## Reproduce

```bash
cd 05-applied-ai-for-business-operations
PYTHONPATH=src python -m ai_ops.evaluate
python -m pytest tests
```
