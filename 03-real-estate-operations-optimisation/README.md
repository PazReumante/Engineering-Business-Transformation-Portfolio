# Real Estate Operations Optimisation

Simulated case on controlling property appraisal requests from first query to closure. This folder holds the AS-IS/TO-BE analysis, an executable state machine, a data model with a seeded synthetic dataset, and a reconciliation with KPIs; all data is synthetic.

**Project ID:** RE  
**Individual contribution:** not yet declared; no historical contribution is claimed.  
**Nature of the work:** AS-IS is an anonymised summary of an inspected internal procedure; TO-BE and code are a prototype.  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [AS-IS / TO-BE and state machine](docs/as-is-to-be.md)

## How it works

Each appraisal request moves through seven states, one step at a time. Skipping a state or going back is rejected.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> pendiente_consulta
    pendiente_consulta --> consulta_enviada
    consulta_enviada --> pendiente_alta
    pendiente_alta --> pendiente_cita
    pendiente_cita --> cita_agendada
    cita_agendada --> informe_en_curso
    informe_en_curso --> cierre: report received, value validated, systems updated
    cierre --> [*]
```

Orders and invoices are then reconciled in both directions. Each mismatch becomes a finding for a person to review; the code never approves, rejects or pays anything.

```mermaid
flowchart LR
    A[Orders] --> C[Two-way reconciliation<br/>cent-exact]
    B[Invoices] --> C
    C --> D[Findings<br/>seven explained kinds]
    C --> E[Operational and financial KPIs]
    D --> F[A person with billing or finance role reviews]
```

## Result and validation

No results are claimed. The state machine, the data model and the reconciliation are tested only against synthetic fixtures (`python -m pytest -q tests`, run from this folder). No QA verdict exists yet.

## Documentation

1. [AS-IS / TO-BE and state machine](docs/as-is-to-be.md) (RE-01)
2. [Data model and synthetic dataset](docs/data-model.md) ([ES](docs/data-model.es.md)) (RE-02): sixteen entities, keys, cardinalities, integrity rules and a deterministic seeded dataset (successful, blocked, duplicate-invoice, orphan-invoice and pending-rebate scenarios).
3. [Reconciliation and KPIs](docs/reconciliation.md) ([ES](docs/reconciliation.es.md)) (RE-03): two-way order and invoice reconciliation with seven explained exception kinds, cent-exact, and operational and financial KPIs.

The twelve standard documentation sections (see [conventions](../docs/conventions.md)) are not yet written and are not linked here.

## Confidentiality

The current process (AS-IS) is based on an internal procedure reviewed first-hand. To protect the confidentiality of the company and its clients, no company, client, lender, person or system name and no original document is published; the data model and the dataset were built for this portfolio from that process.
