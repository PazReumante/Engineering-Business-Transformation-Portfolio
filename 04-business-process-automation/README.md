# Business Process Automation

Operational reporting and billing for service contracts often depend on files that arrive in different layouts, with faults that are easy to carry into an invoice. This case designs how that process can be automated and measured for seven fictitious contracts across several industries, so that every figure can be recomputed by hand.

**Project ID:** BPA  
**Individual contribution:** synthesis of my professional experience in operational reporting and billing.  
**Nature of the work:** synthesis of professional experience, with design data. See [Evidence labels](#evidence-labels).  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [KPI dictionary for 7 fictitious contracts](docs/kpi-dictionary.md) · [ETL, migration and KPI code with tests](docs/etl-migration.md) · [Contract KPI scorecard on public OSHA and NACWA data](contract-kpi-scorecard/README.md)  
**Spanish version:** [README.es.md](README.es.md)

## Problem and constraints

The sources mix layouts and carry malformed dates and numbers and duplicate rows. Two common shortcuts distort the result: averaging ratio KPIs across contracts, and rounding amounts while loading them. The full problem statement (section 3) is not written yet.

## Approach and decision

Fourteen synthetic source files from seven contracts, in seven different layouts, are standardised, loaded into one database and turned into KPIs that can be recomputed by hand.

```mermaid
flowchart LR
    A[14 synthetic sources<br/>7 layouts, CSV and XLSX] --> B[ETL<br/>dates, decimals, status vocabulary]
    B --> C{Validation}
    C -- invalid --> R[Rejects table<br/>with reason and row]
    C -- valid --> D[Idempotent migration<br/>SQLite, dedup, versioned mapping]
    D --> E[Reconciliation<br/>read = loaded + duplicates + rejected]
    D --> F[KPIs<br/>sum of numerators / sum of denominators]
```

Documented decisions:

- Ratio KPIs are aggregated as the sum of numerators over the sum of denominators, not as an average of ratios (worked example in the KPI dictionary).
- Money is held in integer cents; an amount with more than two decimals is rejected, never rounded.
- Re-running the load on unchanged sources changes nothing, so the process can be repeated safely.

Architecture and methodology sections are not yet written.

## Result and validation

The KPI dictionary and the BPA-02 code run on synthetic data. Its 21 automated tests check reconciliation, idempotence and KPIs against fixtures (`python -m pytest -q tests`, run from this folder). Nothing has been run on real data, so no operational result is reported.

## Documentation

1. [KPI dictionary for 7 fictitious contracts](docs/kpi-dictionary.md) (BPA-01)
2. [ETL, migration and KPI calculation](docs/etl-migration.md) (BPA-02, [ES](docs/etl-migracion.es.md))
3. [Anonymous access-recovery case, AS-IS/TO-BE](docs/service-recovery-case.md) (BPA-03). Simulation; not a proven incident.
4. [Contract KPI scorecard, 2019 version and today's version](contract-kpi-scorecard/README.md) (BPA-04, [ES](contract-kpi-scorecard/README.es.md)). Reconstruction of a lost file of mine, on public OSHA and NACWA data.

The twelve standard documentation sections (see [conventions](../docs/conventions.md)) are not written yet.

## Evidence labels

Every claim in this case belongs to one of these categories. Each document says which one applies.

- **Historical (declared):** what happened, as stated by the author. No original artefact is published.
- **Inspected artefact:** an original artefact was reviewed; only an anonymised summary is published.
- **Reconstruction:** a new rebuild of a private or lost artefact, using synthetic or public data.
- **Simulation:** synthetic data and process that model the situation. No claim about the real system.
- **Prototype:** a new proposal that has not been used in operation.

## Confidentiality

This case brings together my professional experience in operational reporting and billing. To respect the confidentiality of employers and clients, no company name, original file, figure or personal data is published. The datasets are design data generated with a fixed seed and include the faults typical of a real operation (mixed layouts, malformed dates and numbers, duplicates), so every result can be recomputed. They contain no client records. The contract KPI scorecard (BPA-04) is the exception: it uses public OSHA and NACWA records of seven US wastewater plants, cited with their source and licence, and no data from my employer.
