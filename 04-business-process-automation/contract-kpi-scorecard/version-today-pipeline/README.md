# Today's version: pipeline and dashboard

Spanish version: [README.es.md](README.es.md). 2019 version: [`../version-2019-excel-dashboard/`](../version-2019-excel-dashboard/README.md).

Today I would keep the data in one long table, validate it before computing anything and generate the dashboard from code, so that each monthly update is one command and every figure carries its source. This folder holds that version, built on the same public OSHA data as the 2019 workbook.

## Files

| File | What it holds |
|---|---|
| [`kpi_long.csv`](kpi_long.csv) | One row per contract and KPI (28), plus three portfolio rows: period, numerator, denominator, value, unit, data status and source |
| [`dashboard.html`](dashboard.html) | Self-contained dashboard, with no external requests: two bar charts and the table of the four KPIs, in light and dark mode |
| `dashboard-today.png` | Static view of the two charts |

![Frequency and severity rates of the seven contracts in 2019, each with the portfolio rate as a dashed line](dashboard-today.png)

## What changes from 2019

| 2019 workbook | Today |
|---|---|
| Formulas copied into each contract sheet | One calculation in code, covered by tests |
| A missing or wrong figure shows up as an odd value | Validation stops the run and names the contract and the problem: a missing plant, zero hours, a negative count, fewer days than cases |
| The source of a figure is in the master sheet | Every row of the long table names its source and its data status |
| The portfolio as a separate formula | The portfolio is the sum of numerators over the sum of denominators, checked against the average of rates in the tests |

## Data status

Each row says where its figure stands: today every row is `public_data` (K08 from NACWA; K09 from OSHA inspections; K10 and K11 from OSHA Form 300A). K09 for A, F and G has numerator 0, denominator 0 and an empty value: there was no finding to close, so there is no rate to compute, and the source column says so.

## Code and tests

The code lives in [`../../src/contract_kpis/`](../../src/contract_kpis/); the modules of this version are `pipeline` and `dashboard`. Tests: `tests/test_contract_kpis.py`.
