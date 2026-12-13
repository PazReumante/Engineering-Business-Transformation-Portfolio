# Business Process Automation

Simulated case on automating operational reporting and billing for service contracts across several industries. The work defines how a process would measure seven fictitious service contracts, so that every figure in a later demo can be recomputed.

**Project ID:** BPA  
**Individual contribution:** Not yet declared. The only artefact so far is a KPI dictionary written for this portfolio; no historical contribution is claimed.  
**Nature of the work:** simulation. See [Evidence labels](#evidence-labels).  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [KPI dictionary for 7 fictitious contracts](docs/kpi-dictionary.md) · [ETL, migration and KPI code with tests](docs/etl-migration.md)

## Problem and constraints

Not yet written. The problem statement (section 3) has not been drafted for this project.

## Approach and decision

So far, one decision is documented: ratio KPIs are aggregated as the sum of numerators over the sum of denominators, not as an average of ratios. The KPI dictionary gives a worked example. Architecture and methodology sections are not yet written.

## Result and validation

No results are claimed. The KPI dictionary and the BPA-02 code use synthetic data only. BPA-02 has 21 automated tests (reconciliation, idempotence, KPI against fixtures: `python3 -m unittest discover -s tests`, run from this folder); nothing has been run against real data, and no QA verdict exists yet.

## Documentation

1. [KPI dictionary for 7 fictitious contracts](docs/kpi-dictionary.md) (BPA-01)
2. [ETL, migration and KPI calculation](docs/etl-migration.md) (BPA-02, [ES](docs/etl-migracion.es.md))
3. [Anonymous access-recovery case, AS-IS/TO-BE](docs/service-recovery-case.md) (BPA-03). Simulation; not a proven incident.

The twelve standard documentation sections (see [conventions](../docs/conventions.md)) are not yet written and are not linked here.

## Evidence labels

Every claim in this case belongs to one of these categories. Each document says which one applies.

- **Historical (declared):** what happened, as stated by the author. No original artefact is published.
- **Inspected artefact:** an original artefact was reviewed; only an anonymised summary is published.
- **Reconstruction:** a new rebuild of a private or lost artefact, using synthetic data.
- **Simulation:** synthetic data and process that model the situation. No claim about the real system.
- **Prototype:** a new proposal that has not been used in operation.

## Confidentiality

No original company files, names, figures or personal data are published. Data in this folder is synthetic, generated from scratch, or public, and is labelled as such.
