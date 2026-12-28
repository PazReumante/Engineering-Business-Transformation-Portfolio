# BPA-02: ETL, data migration and KPI calculation

- **Depends on:** BPA-01 ([KPI dictionary](kpi-dictionary.md) v1.0)
- **Evidence label:** rebuilt on public data, with automated tests. Sources: [data/README.md](../data/README.md).
- **Spanish version:** [etl-migracion.es.md](etl-migracion.es.md)

## What it does

BPA-02 joins two public sources with different structures into one SQLite model of plant indicators: EPA discharge monitoring values (one row per permit, parameter and month) and OSHA annual safety summaries (one row per establishment and year). Each row is checked, standardised and loaded, or rejected with its reason and row number; each load is reconciled before any KPI is computed.

```mermaid
flowchart LR
    A[EPA DMR Nevada<br/>FY2013-FY2019] --> X[extract<br/>SHA-256, sanitary permits,<br/>19 columns]
    B[OSHA Form 300A 2019] --> Y[extract<br/>NAICS 2213, no names,<br/>EIN or address]
    X --> E[ETL<br/>dates, decimals,<br/>codes, consistency]
    Y --> E
    E -- invalid --> R[rejects<br/>reason and row]
    E -- valid --> M[migration<br/>SQLite, deduplication,<br/>versioned mapping]
    M --> C[reconciliation<br/>read = loaded + duplicates<br/>+ merged + rejected]
    M --> K[KPI-01 to KPI-06<br/>sum of numerators /<br/>sum of denominators]
```

| Module (`src/bpa/`) | Role |
|---|---|
| `sources.py` | Columns kept from each source and the code lists the rules accept (limit operators, limit types, NODI and violation codes, OSHA size bands) |
| `extract.py` | Builds the two committed extracts from the publishers' files, after checking their SHA-256 |
| `etl.py` | Reads each file (UTF-8, or Latin-1 as EPA publishes it), parses dates, exact decimals and whole counts, and applies the row rules |
| `migration.py` | Versioned mapping (`MAPPING_VERSION = "map-v2"`), SQLite destination, deduplication, rejects, reconciliation and idempotent snapshot load |
| `kpis.py` | KPI-01 to KPI-06 as the dictionary defines them, and the check of EPA's violation flag |
| `__main__.py` | `python -m bpa run` and `python -m bpa extract` |

## Rules

- **Natural keys:** an EPA value is identified by permit, outfall, limit set, parameter, monitoring location, statistical base, value type and period end; an OSHA summary by establishment and year.
- **Exact numbers:** values and limits are held as exact decimals (`0.20000001` stays `0.20000001`); OSHA counts must be whole and not negative. Nothing is rounded on load.
- **Row rules, EPA:** a key field, a period end date, a known limit type, NODI code and violation code are required; a limit needs its operator and an operator needs its limit; a row cannot carry both a value and a NODI code; days late cannot be negative.
- **Row rules, OSHA:** establishment, state and a known size band are required; hours worked must be above 0 and within what the size band's largest workforce could work in a year.
- **Deduplication:** identical rows with the same key keep one copy and count the rest as `duplicates`. EPA publishes some values twice, once per violation (`D90` late and `E90` over the limit): those copies are merged into one value with both codes and counted as `merged`. Any other difference under the same key rejects every copy (`KEY_CONFLICT`).
- **Snapshot load:** each file is the full current state of its source. A row no longer present is removed and counted; earlier rejects of that source are replaced. Each source loads in one transaction.
- **Reconciliation:** `read = loaded + duplicates + merged + rejected`, and the destination holds exactly the loaded rows (`SourceReport.reconciled`).
- **Idempotence:** a second run on unchanged files inserts, updates and removes nothing.

## Result on the committed extracts

| Source | Read | Loaded | Merged | Rejected | Reconciled |
|---|---|---|---|---|---|
| EPA DMR | 100,185 | 100,175 | 10 | 0 | yes |
| OSHA 300A | 867 | 863 | 0 | 4 (`HOURS_ABOVE_SIZE_LIMIT`) | yes |

The four OSHA summaries report more hours than their size band allows. One of them reports 1,878,725 hours with 9 employees and size band 1 (fewer than 20 people), which at most work 166,440 hours a year. The KPI results are in the [dictionary](kpi-dictionary.md#5-portfolio-results) and in [`kpi_values.csv`](../data/kpi_values.csv).

## How to verify

```sh
cd 04-business-process-automation
python3 -m pytest -q tests                  # BPA-02 and BPA-04 tests
PYTHONPATH=src python3 -m bpa run           # rewrites data/load_report.csv and data/kpi_values.csv
```

`test_run_reproduces_committed_outputs` runs the pipeline in a temporary folder and checks that both result files match the committed ones byte for byte.
