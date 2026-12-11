# Reconciliation and KPIs (RE-03)

[Versión en español](reconciliation.es.md)

**Nature:** prototype. The rules are a design for the simulated case and run only on the synthetic dataset from `src/re_ops/fixtures.py`. No real invoice, vendor or amount appears here.
**Code:** `src/re_ops/reconcile.py` (two-way order and invoice reconciliation) and `src/re_ops/kpis.py` (operational and financial indicators).
**Depends on:** [Data model and synthetic dataset](data-model.md) (RE-02) and the [state machine](as-is-to-be.md) (RE-01).

If this document and the code disagree, this document wins and the code is the defect.

## 1. What the reconciliation does

It reads one dataset and compares the two sides of the billing process:

- **Orders side:** appraisal orders, their agreed fee and whether the valuation report has arrived.
- **Invoices side:** vendor invoices, their lines, the order each line quotes, the cost allocations, approvals and payments.

The result is a list of findings. A finding is a question for a person with the `billing` or `finance` role. The code never changes the dataset, never approves, rejects or pays, and never resolves an exception.

Money is integer cents everywhere. A difference is reported to the cent; nothing is rounded.

## 2. Rules

Each rule produces at most one finding per subject. The subject field is the one fixed by the data model for that exception kind (`EXCEPTION_SUBJECT` in `schema.py`).

| Kind | Subject | Detected when | Difference reported |
| --- | --- | --- | --- |
| `duplicate_invoice` | `invoice_id` | Two or more invoices share vendor and invoice number (number compared trimmed and in upper case). The earliest issued, then lowest id, is the original; every later one is a finding. | none |
| `orphan_invoice_line` | `line_id` | The order quoted on the line matches no appraisal order. | none |
| `amount_mismatch` | `line_id` | The line amount differs from the agreed fee of the quoted order. | billed minus agreed |
| `misallocation` | `line_id` | The line's cost is allocated to an order other than the one it quotes, or a paid, non-rejected line is not allocated in full. | line minus allocated (second case) |
| `state_out_of_sync` | `order_id` | Cost is allocated to an order whose valuation report has not arrived. | none |
| `order_without_invoice` | `order_id` | The valuation report has arrived but no allocation and no valid invoice line refers to the order. | none |
| `rebate_pending` | `rebate_id` | A rebate is still pending and its period ended on or before the cut-off date. | rebate amount |

Order of precedence and exclusions:

1. Lines of an invoice already reported as a duplicate are not checked again, so one problem gives one finding.
2. An orphan line is not checked for amount or allocation: there is no order to compare with.
3. Rejected and duplicate invoices do not count as billing an order for `order_without_invoice`.
4. An order whose report has not arrived is not due for billing yet, so it never produces `order_without_invoice`.

The report is sorted by kind, in the order of the table above, then by subject id. The same dataset always gives the same report.

### Recorded exceptions

The dataset can already hold exceptions recorded by a person. `reconcile()` compares them with the findings:

- **confirmed:** detected and recorded.
- **new:** detected but not recorded yet. A person should record and review it.
- **stale:** recorded and still open, but no longer detected. A person should check whether it can be resolved.

On the default dataset there are three confirmed findings, no new ones and no stale ones.

## 3. KPIs

All KPIs describe the dataset at its cut-off date (`as_of`). Durations are whole days. Percentiles use the nearest-rank method. Ratios are returned as numerator and denominator, never as a pre-computed percentage.

| KPI | Formula | Population |
| --- | --- | --- |
| `cases_open`, `cases_closed`, `cases_total` | count of cases | all cases |
| `backlog_by_state` | count of open cases per state | cases not in `cierre` |
| `cases_blocked` | open cases with at least one applicable mandatory document not received | open cases |
| `open_age_days` | median and p90 of cut-off date minus opening date | open cases |
| `cycle_time_days` | median and p90 of closing date minus opening date | closed cases with a closing event |
| `document_completeness` | mandatory applicable documents received / mandatory applicable documents expected | all cases |
| `invoices_by_status` | count per status: `paid`, `approved_unpaid`, `pending_approval`, `rejected` (latest approval decision wins) | all invoices |
| `reconciled_cents` | sum of allocations on paid lines with no finding | paid invoices |
| `unreconciled_cents` | sum of line amounts on lines or invoices with a finding | all invoice lines |
| `exceptions_open_by_kind` | count of recorded exceptions with no resolution date | recorded exceptions |
| `findings` | number of findings from section 2 | dataset |
| `rebate_pending_cents` | sum of pending rebate amounts | rebates |

## 4. How to run it

From this project folder:

```bash
python -m unittest discover -s tests
PYTHONPATH=src python -m re_ops.kpis
```

The second command prints the KPIs as JSON and then one line per finding. Its output on the default dataset is synthetic and illustrates the rules; it is not a result about any real process.

## 5. Verification

`tests/test_reconcile.py` checks that:

- the default dataset gives exactly the three planned anomalies, also for other seeds;
- the recorded exceptions match the findings;
- each rule fires on a dataset changed to break it, including a one-cent amount difference;
- the KPIs add up (backlog equals open cases, money is `int`).

## 6. Limits

- Matching uses the order reference written on the line. Fuzzy matching of mistyped references is out of scope.
- Rebates are checked for settlement only; the rebate base and amount are validated by the data model (RE-02).
- No currency other than euro cents and no partial payments are modelled.
