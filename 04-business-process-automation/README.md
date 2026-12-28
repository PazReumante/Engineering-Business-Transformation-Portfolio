# Business Process Automation

Whoever runs several treatment plants answers two questions every month: does each plant meet its discharge permit and report on time, and how often and how seriously are people hurt at work. The answers come from sources with different structures, and a wrong join or a wrong average changes the figure a manager acts on. This case builds that reporting process on public records, 100,185 monthly discharge values of 23 sanitary treatment plants in Nevada (EPA, FY2013 to FY2019) and the 2019 safety summaries of 863 US water and sewage establishments (OSHA), so that every figure can be recomputed by hand.

**Project ID:** BPA  
**Individual contribution:** synthesis of my professional experience in operations and maintenance reporting and KPIs; author of this case.  
**Nature of the work:** synthesis of professional experience, rebuilt on public data. See [Evidence labels](#evidence-labels).  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [KPI dictionary](docs/kpi-dictionary.md) · [ETL, migration and KPI code with tests](docs/etl-migration.md) · [Data sources](data/README.md) · [Contract KPI scorecard on public OSHA and NACWA data](contract-kpi-scorecard/README.md)  
**Spanish version:** [README.es.md](README.es.md)

## Problem and constraints

The two sources describe different things: EPA records one value per permit, parameter and month, and OSHA one summary per establishment and year. Each brings its own faults. EPA publishes some values twice, once per violation; it marks missing values with codes that mean very different things (no discharge, below detection limit, sample lost); and its violation flag does not always match the limit as written. Some OSHA summaries report more hours than their workforce could work. Averaging ratios across plants, a common shortcut, moves the portfolio figure by several points.

## Approach and decision

```mermaid
flowchart LR
    A[EPA DMR<br/>23 plants, 100,185 values] --> E[ETL<br/>exact decimals, codes,<br/>consistency rules]
    B[OSHA 300A 2019<br/>867 establishments] --> E
    E -- invalid --> R[Rejects table<br/>with reason and row]
    E -- valid --> D[Idempotent migration<br/>SQLite, deduplication,<br/>versioned mapping]
    D --> C[Reconciliation<br/>read = loaded + duplicates<br/>+ merged + rejected]
    D --> F[KPI-01 to KPI-06<br/>sum of numerators /<br/>sum of denominators]
```

Documented decisions:

- Ratio KPIs aggregate as the sum of numerators over the sum of denominators. In FY2017 that gives 97.6 % effluent limit compliance; the average of the plants' ratios would give 91.9 % ([worked example](docs/kpi-dictionary.md#3-aggregation-rule)).
- Values are held as exact decimals and nothing is rounded on load; KPIs are rounded only when written.
- A value EPA publishes twice, once per violation, is merged into one value with both codes; any other difference under the same key rejects every copy.
- Re-running the load on unchanged files changes nothing, so the process can be repeated safely.
- The extracts keep no names, tax numbers or addresses, and leave out the establishments of my former employers.

## Result and validation

Both sources reconcile: EPA 100,185 rows read, 100,175 values loaded and 10 merged; OSHA 867 summaries read, 863 loaded and 4 rejected for reporting more hours than their size band allows. In FY2019 the 23 plants met 98.3 % of their enforceable limits, reported 93.2 % of their values on time and measured 94.6 % of what was due. In 2019 the OSHA establishments recorded 11.1 lost-time cases and 372.7 lost days per million hours worked.

The 30 BPA-02 tests check every row rule, the merge of double-published values, reconciliation, idempotence, each KPI against an independent count, and that the committed result files are reproduced byte for byte (`python -m pytest -q tests`, run from this folder).

## Documentation

1. [KPI dictionary](docs/kpi-dictionary.md) (BPA-01, [ES](docs/kpi-dictionary.es.md))
2. [ETL, migration and KPI calculation](docs/etl-migration.md) (BPA-02, [ES](docs/etl-migracion.es.md))
3. [Data sources, licences and selection rules](data/README.md) ([ES](data/README.es.md))
4. [Anonymous access-recovery case, AS-IS/TO-BE](docs/service-recovery-case.md) (BPA-03). Its rebuild on public data waits for its source case to be confirmed.
5. [Contract KPI scorecard, 2019 version and today's version](contract-kpi-scorecard/README.md) (BPA-04, [ES](contract-kpi-scorecard/README.es.md)). Rebuild of a lost file of mine, on public OSHA and NACWA data.

The twelve standard documentation sections (see [conventions](../docs/conventions.md)) are not written yet.

## Evidence labels

Every claim in this case belongs to one of these categories. Each document says which one applies.

- **Original work:** what I did at the time, shown with the original artefact or, where the artefact is private, with its method and a summary.
- **Rebuilt on public data:** the same method run today on a real public dataset, with its source, licence and download date.
- **Today's improvement:** what I would do now with the same problem, shown next to the original.

## Confidentiality

This case brings together my professional experience in operations and maintenance reporting. To respect the confidentiality of employers and clients, no company name, original file, figure or personal data from them is published. BPA-01 and BPA-02 run on public EPA and OSHA records, cited in [data/README.md](data/README.md) with their source, licence and download date. BPA-04 uses public OSHA and NACWA records of seven US wastewater plants, cited in [its data file](contract-kpi-scorecard/data/README.md).
