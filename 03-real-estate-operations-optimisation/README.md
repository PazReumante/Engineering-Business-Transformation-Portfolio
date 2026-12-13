# Real Estate Operations Optimisation

Simulated case on controlling property appraisal requests from first query to closure. This folder holds the AS-IS/TO-BE analysis, an executable state machine, a data model with a seeded synthetic dataset, and a reconciliation with KPIs; all data is synthetic.

**Project ID:** RE  
**Individual contribution:** not yet declared; no historical contribution is claimed.  
**Nature of the work:** AS-IS is an anonymised summary of an inspected internal procedure; TO-BE and code are a prototype.  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [AS-IS / TO-BE and state machine](docs/as-is-to-be.md)

## Result and validation

No results are claimed. The state machine, the data model and the reconciliation are tested only against synthetic fixtures (`python -m unittest discover -s tests`). No QA verdict exists yet.

## Documentation

1. [AS-IS / TO-BE and state machine](docs/as-is-to-be.md) (RE-01)
2. [Data model and synthetic dataset](docs/data-model.md) ([ES](docs/data-model.es.md)) (RE-02): sixteen entities, keys, cardinalities, integrity rules and a deterministic seeded dataset (successful, blocked, duplicate-invoice, orphan-invoice and pending-rebate scenarios).
3. [Reconciliation and KPIs](docs/reconciliation.md) ([ES](docs/reconciliation.es.md)) (RE-03): two-way order and invoice reconciliation with seven explained exception kinds, cent-exact, and operational and financial KPIs.

The twelve standard documentation sections (see [conventions](../docs/conventions.md)) are not yet written and are not linked here.

## Confidentiality

No company, client, lender, person or system name appears here. Private source material is not published.
