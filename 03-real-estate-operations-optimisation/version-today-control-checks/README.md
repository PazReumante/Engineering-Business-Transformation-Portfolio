# Today's version: automatic checks across operations, finance and payments

The 2026 control reads one row at a time: a state, two day counts and an alert. It cannot see a difference between two records of the same case, or between the state of a case and its money. Today's version looks at the whole case and at every source it has: steps, amounts, payments and the total the system recorded. Each inconsistency becomes a finding with a question and an owner; the code changes nothing and decides nothing. Spanish version: [README.es.md](README.es.md).

## Files

| File | What it is |
|---|---|
| [`findings.csv`](findings.csv) | One row per finding: check, owner, case and detail (in Spanish, as in the 2026 workbooks). |
| [`findings-summary.csv`](findings-summary.csv) | One row per check: findings, and findings on cases that the 2026 alert marks as closed. |

The code is `opcontrol.checks`, in [`src/`](../src/opcontrol/checks.py).

## Checks and results on the whole log

| Id | Check | Question for the owner | Owner | Findings | On cases closed in 2026 |
|---|---|---|---|---|---|
| C01 | Base amount missing or zero | Is the amount of the obligation missing? | operations | 36 | 14 |
| C02 | Repeated event | Was the same step recorded twice with the same date and amounts? | operations | 0 | 0 |
| C03 | Penalty outside the deadline | Was the penalty added without notification or outside the payment window? | operations | 0 | 0 |
| C04 | Collection of a settled debt | Was a paid obligation sent to collection? | finance | 3 | 0 |
| C05 | Collection after a partial payment | Does the amount sent to collection deduct what was paid? | finance | 2,124 | 0 |
| C06 | Overpayment | Should the excess be refunded or offset? | finance | 1,186 | 1,152 |
| C07 | Partial payment left open | What is the next step for the open balance? | finance | 7,300 | 0 |
| C08 | Payments differ from the recorded total | Which of the two payment records is right? | finance | 50 | 18 |
| C09 | Dismissed with payment or collection | Was the payment returned or the collection withdrawn? | finance | 17 | 4 |
| C10 | Collection during an appeal | Was the case sent to collection before the appeal was resolved? | operations | 130 | 0 |
| | **Total** | | | **10,846** | **1,188** |

The last column applies the 2026 alert at the end of the log (18 June 2013). 1,188 findings fall on cases it marks as OK, and 1,152 of them are overpayments: the row says the case is done, and the money says otherwise. C02 and C03 find nothing in this log; they stay because a control that passes is also evidence.

## What changes from 2026

| 2026 | Today |
|---|---|
| One row per case, read alone | Every record of the case, compared with each other |
| The state is typed and trusted | The state is checked against the money |
| Duplicates and blanks shown by colour | Each inconsistency listed with a question and an owner |
| An alert per row | A finding per difference, ordered by check and case |
| Monthly totals by pivot table | Totals per check, regenerated from the source in seconds |

## Limits

- The checks read the log as published. A finding is a question, not an error: an overpayment may already have been refunded outside the log.
- C07 counts open balances at the end of the log; cases created close to that date had no time to reach collection.
- The dismissal code is taken as recorded; the log does not explain each code.
