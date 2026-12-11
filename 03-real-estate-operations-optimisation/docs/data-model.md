# Data model and synthetic dataset (RE-02)

[Versión en español](data-model.es.md)

**Nature:** prototype. The model is a design for the simulated case; it is not a copy of any real system. Every record in the dataset is synthetic, generated from scratch by `src/re_ops/fixtures.py`.
**Code:** `src/re_ops/schema.py` (entities, keys, relationships, integrity rules) and `src/re_ops/fixtures.py` (deterministic dataset).
**Depends on:** [AS-IS / TO-BE and state machine](as-is-to-be.md) (RE-01). The case lifecycle is the RE-01 state machine; this model does not redefine it.

If this document and the code disagree, this document wins and the code is the defect.

## 1. Conventions

| Rule | Detail |
| --- | --- |
| Money | Integer euro cents (`int`), in fields ending `_cents`. Floats and booleans are rejected. All amounts are net; tax is out of scope. |
| Identifiers | Every `*_id` starts with `SYN-` so that synthetic data labels itself. |
| Dates | `datetime.date` (no time). No date may be later than the dataset cut-off `as_of`. |
| People | Never stored. Actions are attributed to a role: `operations`, `billing`, `finance` or `system`. |
| Names | Vendors have a synthetic label ("Synthetic appraisal firm A"). No company, lender, person or place name appears. |
| Records | Immutable (frozen dataclasses). Changes are new events, not edits. |
| Dependencies | Python standard library only. |

## 2. Entities

Sixteen entities, grouped by domain. PK = primary key.

### Operations

| Entity | PK | Main fields | Meaning |
| --- | --- | --- | --- |
| `asset` | `asset_id` | `asset_type`, `protected_housing`, `has_parking` | The property to appraise. The two flags decide which documents apply. |
| `case` | `case_id` | `asset_id`, `opened_on`, `state`, `urgency`, `works` | One appraisal request. `state`, `urgency` and `works` are the three independent RE-01 dimensions. |
| `document_requirement` | `requirement_id` | `code`, `mandatory`, `applies_when`, `max_age_days` | Catalogue of documents needed before the value query (RE-01, A-03). |
| `document_status` | (`case_id`, `requirement_id`) | `status` (`missing`, `received`, `expired`), `received_on` | Status of each applicable document for each case. |
| `appraisal_order` | `order_id` | `case_id`, `vendor_id`, `order_date`, `fee_cents` | The order ("alta") with an appraisal firm. `order_date` is the only bridge between operations and billing (RE-01, A-05). |
| `operational_event` | `event_id` | `case_id`, `occurred_on`, `from_state`, `to_state` | One state transition of a case. |
| `valuation_report` | `report_id` | `order_id`, `received_on`, `appraised_value_cents`, `agreed_price_cents`, `value_validated`, `systems_updated` | The report and the two closure checks that depend on it. |

### Billing

| Entity | PK | Main fields | Meaning |
| --- | --- | --- | --- |
| `vendor` | `vendor_id` | `label`, `lender_approved` | An appraisal firm (synthetic label). |
| `invoice` | `invoice_id` | `vendor_id`, `invoice_number`, `issued_on` | Invoice header. The total is the sum of its lines; it is not stored. |
| `invoice_line` | `line_id` | `invoice_id`, `line_no`, `order_ref`, `description`, `amount_cents` | One billed item. `order_ref` is free text as written by the vendor and may quote an order that does not exist. |
| `cost_allocation` | `allocation_id` | `line_id`, `order_id`, `amount_cents` | The resolved link between a line and an order. A line without allocations is not yet matched. |
| `approval_event` | `approval_id` | `invoice_id`, `decided_on`, `decision`, `role` | Approval or rejection of an invoice. The latest decision in force wins. |
| `payment_event` | `payment_id` | `invoice_id`, `paid_on`, `amount_cents` | A payment, total or partial. |
| `rebate` | `rebate_id` | `vendor_id`, `period_start`, `period_end`, `rate_bp`, `base_cents`, `amount_cents`, `status`, `settled_on` | Volume rebate ("rappel") owed by a vendor for a period. `amount_cents = base_cents * rate_bp // 10000` (basis points, rounded down). |

### Control

| Entity | PK | Main fields | Meaning |
| --- | --- | --- | --- |
| `reconciliation_exception` | `exception_id` | `kind`, `opened_on`, `resolved_on`, `note`, one subject field | A finding of the reconciliation. The subject field depends on `kind` (section 4). |
| `audit_event` | `audit_id` | `recorded_on`, `entity`, `entity_id`, `action`, `role` | Trace of who (by role) created each record. Composite keys are joined with `/`. |

## 3. Relationships and cardinalities

Read each row as "one parent has *N* children; each child references exactly one parent (or none, if optional)".

| Foreign key | Parent | Children per parent | Optional | Note |
| --- | --- | --- | --- | --- |
| `case.asset_id` | `asset` | 0..N | no | An asset may be appraised more than once. |
| `document_status.case_id` | `case` | 1..N | no | Exactly one row per applicable requirement (rule D1). |
| `document_status.requirement_id` | `document_requirement` | 0..N | no | |
| `appraisal_order.case_id` | `case` | 0..1 | no | At most one order per case; it exists only once the case is registered (rule C3). |
| `appraisal_order.vendor_id` | `vendor` | 0..N | no | |
| `operational_event.case_id` | `case` | 0..N | no | A case still at the first state has no events. |
| `valuation_report.order_id` | `appraisal_order` | 0..1 | no | |
| `invoice.vendor_id` | `vendor` | 0..N | no | |
| `invoice_line.invoice_id` | `invoice` | 1..N | no | An invoice without lines cannot exist. |
| `cost_allocation.line_id` | `invoice_line` | 0..N | no | A line can be split across orders. |
| `cost_allocation.order_id` | `appraisal_order` | 0..N | no | An order can be billed across lines. |
| `approval_event.invoice_id` | `invoice` | 0..N | no | |
| `payment_event.invoice_id` | `invoice` | 0..N | no | |
| `rebate.vendor_id` | `vendor` | 0..N | no | |
| `reconciliation_exception.order_id` | `appraisal_order` | 0..N | yes | Set only for kinds that point to an order. |
| `reconciliation_exception.invoice_id` | `invoice` | 0..N | yes | Set only for kinds that point to an invoice. |
| `reconciliation_exception.line_id` | `invoice_line` | 0..N | yes | Set only for kinds that point to a line. |
| `reconciliation_exception.rebate_id` | `rebate` | 0..N | yes | Set only for kinds that point to a rebate. |

`invoice_line.order_ref` is deliberately **not** a foreign key: it is what the vendor wrote. The checked link is `cost_allocation.order_id`. `audit_event.entity_id` is a polymorphic reference checked by rule A1.

```text
asset 1──N case 1──N document_status N──1 document_requirement
              │ 1──N operational_event
              │ 1──0..1 appraisal_order 1──0..1 valuation_report
              │              │ 1──N cost_allocation N──1 invoice_line N──1 invoice
vendor 1──N appraisal_order                                              │
vendor 1──N invoice 1──N approval_event / payment_event                  │
vendor 1──N rebate          reconciliation_exception ──0..1 order / invoice / line / rebate
```

### Unique constraints besides the primary key

| Entity | Unique fields |
| --- | --- |
| `document_requirement` | `code` |
| `invoice_line` | (`invoice_id`, `line_no`) |
| `audit_event` | (`entity`, `entity_id`, `action`) |

(`invoice.vendor_id`, `invoice.invoice_number`) is **not** unique on purpose: a vendor can send the same invoice twice, and the model must be able to hold that so reconciliation can find it.

## 4. Integrity rules

`schema.validate(dataset)` returns the list of violations (empty = valid) and never raises. It rejects only data that **cannot exist**. Anomalies that do occur in operations stay valid data so that the reconciliation step (RE-03) can detect them: duplicate invoice numbers, orphan invoice lines, unmatched or partially allocated lines, pending rebates, amounts that differ from the order fee.

| ID | Rule |
| --- | --- |
| K1 | Primary keys and the unique constraints of section 3 are unique. |
| K2 | Every foreign key resolves; required ones are set; 0..1 and 1..N cardinalities hold. |
| T1 | Amounts are non-negative `int` cents; identifiers start with `SYN-`; dates are dates and not after `as_of`. |
| D1 | Each case has exactly one `document_status` per applicable requirement (applicability from the asset flags). |
| D2 | `received_on` is set if and only if the document is not `missing`. `max_age_days`, when set, is positive. |
| C1 | Replaying a case's events through the RE-01 state machine is accepted and ends at `case.state`; event dates never go backwards. |
| C2 | Closing uses the report's checks: received, value validated and systems updated. |
| C3 | An order exists if and only if the case reached `pendiente_cita`; its `order_date` equals the date of that transition. |
| C4 | A report exists only from `informe_en_curso` and is not received before the order date. |
| B1 | Invoice lines, allocations and payments have positive amounts. |
| B2 | An allocation's order date is not after the invoice issue date (no payment obligation before the order, RE-01 A-05). |
| B3 | Allocations to a line do not exceed the line amount. |
| B4 | Approvals are not dated before the invoice. A payment needs an approval in force on the payment date. |
| B5 | Payments to an invoice do not exceed its total. |
| R1 | Rebate period is ordered; `0 <= rate_bp <= 10000`; `amount_cents` follows the formula; `settled_on` is set if and only if `settled`, and after the period end. |
| X1 | A reconciliation exception sets exactly the subject field of its kind, has a note and is not resolved before it opens. |
| A1 | Every record has one `create` audit event, and every audit event points to an existing record. |

Subject field per exception kind:

| `kind` | Subject field |
| --- | --- |
| `order_without_invoice` | `order_id` |
| `orphan_invoice_line` | `line_id` |
| `duplicate_invoice` | `invoice_id` |
| `amount_mismatch` | `line_id` |
| `state_out_of_sync` | `order_id` |
| `misallocation` | `line_id` |
| `rebate_pending` | `rebate_id` |

## 5. Synthetic dataset

`fixtures.build_dataset(seed=20261210, background_cases=6)` builds a dataset with cut-off date 2026-06-30. Same seed and arguments give the same dataset. The seed changes amounts, dates and background cases; the named scenarios keep the same identifiers for every seed (`fixtures.SCENARIOS`), so tests and RE-03 can refer to them.

| Scenario | Identifiers | What it shows |
| --- | --- | --- |
| Successful cases | `SYN-C-001` to `SYN-C-004` | Closed with a validated report, allocated and paid in full. |
| Healthy cases in flight | `SYN-C-005` to `SYN-C-007` | Report in progress, visit scheduled, waiting for the order. |
| Blocked cases | `SYN-C-008`, `SYN-C-009` | Value query not sent: land-registry extract missing (008) or too old (009). |
| Paid invoices | `SYN-I-001` to `SYN-I-003` | One two-line invoice and two single-line invoices. |
| Duplicate invoice | `SYN-I-004` | Same vendor and number as `SYN-I-002`; rejected, not paid, with a `duplicate_invoice` exception. |
| Orphan invoice | `SYN-I-005` | Its line quotes `SYN-O-999`, which does not exist; no allocation, not paid, with an `orphan_invoice_line` exception. |
| Settled rebate | `SYN-RB-001` | Vendor A, first quarter. |
| Pending rebate | `SYN-RB-002` | Vendor B, second quarter, not settled at the cut-off, with a `rebate_pending` exception. |

The fixture records only the exceptions that the scenarios need. Detecting exceptions is RE-03's job, not this dataset's.

## 6. Verification

```bash
cd 03-real-estate-operations-optimisation
python3 -m unittest discover -s tests -v
```

The tests check: the sixteen entities; that the default dataset and the datasets for seeds 0–39 pass `validate`; determinism; stable scenario identifiers; integer cents and `SYN-` identifiers; each scenario; that each integrity rule rejects a corrupted copy of the dataset; and that this document and its Spanish version name every entity and every foreign key.

## 7. Limits

- Synthetic prototype: it says nothing about volumes, fees, prices or rebate rates of any real operation.
- Tax, currencies other than the euro, credit notes and partial approvals are out of scope.
- Exception detection and the reconciliation report are RE-03.
