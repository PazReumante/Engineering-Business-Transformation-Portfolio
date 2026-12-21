# Contract KPI scorecard

Spanish version: [README.es.md](README.es.md). Part of [Business Process Automation](../README.md) (BPA-04).

In 2018 and 2019, at a water treatment company whose name is kept confidential, I designed a monthly KPI file for the operation and maintenance contracts and fed it every month. My direct manager, the deputy manager of O&M, used it to evaluate each contract administrator month by month and over the year. The file was lost. This case rebuilds it in two versions: one faithful to the 2019 workbook, and one as I would build it today.

## Two versions

| Folder | What it holds | Evidence label |
|---|---|---|
| [`version-2019-excel-dashboard/`](version-2019-excel-dashboard/README.md) | Excel workbook with macros and the 2019 structure: a dashboard that links to seven contract sheets, each with its administrator and its KPIs, all fed by formulas from one master sheet, with buttons to move between sheets and to load the month's data | Reconstruction on public data |
| [`version-today-pipeline/`](version-today-pipeline/README.md) | Long table, validation and Python code that build the same KPIs, and a self-contained HTML dashboard | Prototype on public data |

How the original file worked and how it was used is **historical (declared)**: it is my account, and no original is published.

![Frequency and severity rates of the seven contracts in 2019, each with the portfolio rate as a dashed line](version-today-pipeline/dashboard-today.png)

## The eleven KPIs

The original file had ten KPIs in five areas: revenue, costs, maintenance, compliance with the integrated management system (SGI) and safety. Its SGI KPI covered two things, the normalisation plan and the samples within limits. Here they are two KPIs, so the case has eleven.

| Code | KPI | Formula | Goal | Public data |
|---|---|---|---|---|
| K01 | Revenue vs. budget | Actual revenue / budgeted revenue x 100 | 100 % or more | None |
| K02 | Costs vs. budget | Actual costs / budgeted costs x 100 | 100 % or less | None |
| K03 | EBITDA margin vs. contract P&L | EBITDA / revenue x 100 | Margin of each contract's restated P&L | None |
| K04 | Preventive maintenance plan compliance | Preventive tasks done / scheduled x 100 | Above 90 % | None |
| K05 | Critical equipment availability | Available hours / hours in the period x 100 | Above 90 % | None |
| K06 | Work order closure | Work orders closed / created x 100 | Above 95 % | None |
| K07 | Normalisation plan compliance | Average completion of the plan's three components, in % | Above 90 % | None |
| K08 | Samples within limits | Samples within the limit / samples analysed x 100 | 100 % | Source pending (EPA ECHO) |
| K09 | Findings closure | Findings closed / opened x 100, and actions open for more than 60 days | 100 % or more, with no action open for more than 60 days | None |
| K10 | Frequency rate | Cases with days away x 1,000,000 / hours worked | 8.6 or less | OSHA |
| K11 | Severity rate | Days away x 1,000,000 / hours worked | 438.9 or less | OSHA |

Where each goal comes from:

- **K01, K02:** the indicator's own test, meeting the budget.
- **K03, K07 and the 60 days of K09:** the company's training material for contract administrators, which I reviewed; only these summaries are published (**inspected artefact**). The 100 % of K09 means closing at least as many findings as are opened.
- **K04:** SMRP Best Practices, metric 5.4.14, as cited by [Reliability Magazine](https://reliamag.com/topics/guides/pm-compliance-rate-benchmarks); the SMRP guide itself is paid and I did not read it.
- **K05, K06:** the KPI tables of [PNNL's O&M Best Practices](https://www.pnnl.gov/projects/om-best-practices/applying-key-performance-indicators) (US Department of Energy, FEMP): availability above 90 %, and work order backlog below 5 %, which K06 reads as closure above 95 %.
- **K08:** [40 CFR 122.41(a)](https://www.law.cornell.edu/cfr/text/40/122.41): the discharge permit requires compliance with all its conditions.
- **K10, K11:** the 2019 rate of the 101 wastewater establishments (NAICS 221320) with 100,000 hours or more in the same OSHA file (281 cases and 14,365 days in 32,732,273 hours), the group the seven plants were chosen from.

I found no public source of finance, maintenance or management-system figures by plant, so K01 to K07 and K09 have formula, frequency and goal but no figures. Neither version fills them with invented values.

## Data

The seven contracts, A to G, are seven US wastewater treatment plants, one per contract. Their safety figures come from the public records that each plant filed with OSHA for 2019 (Form 300A). The selection rule, the columns and the licence are in [`data/README.md`](data/README.md).

| Contract | Frequency rate | Severity rate |
|---|---|---|
| A | 15.0 | 519.4 |
| B | 2.3 | 244.1 |
| C | 8.6 | 80.7 |
| D | 22.2 | 1,235.3 |
| E | 11.3 | 1,028.2 |
| F | 8.0 | 376.4 |
| G | 3.1 | 74.8 |
| Portfolio | 10.4 | 490.0 |
| Goal (2019 sector) | 8.6 or less | 438.9 or less |

B, C, F and G meet both safety goals; A, D and E meet neither. Contract C sits exactly on the frequency goal (8.6).

Rates are per million hours worked. The portfolio rate is the sum of numerators over the sum of denominators (45 cases x 1,000,000 / 4,336,782 hours), not the average of the seven rates, which would give 10.1.

## How to run it

From `04-business-process-automation`:

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m contract_kpis                                # rebuilds both versions from data/
PYTHONPATH=src python -m contract_kpis --select "ITA Data CY 2019.csv"  # first rebuilds data/ from OSHA's national file
python -m pytest -q tests/test_contract_kpis.py
```

The code is in [`../src/contract_kpis/`](../src/contract_kpis/): `catalogue` (the eleven KPIs), `sources` (OSHA extract), `pipeline` (long table, validation, portfolio), `workbook_2019` (Excel), `vba_build` (VBA project of the macros) and `dashboard` (HTML and PNG).

## Limits

- The 2019 file was monthly. OSHA publishes one figure per plant and year, so K10 and K11 are annual here.
- OSHA counts injuries and illnesses with days away from work, and caps days away at 180 per case. Its rates are not comparable with the ones the original file reported.
- K08 waits for the plants' sampling records in EPA ECHO, which this environment could not download.
- The plants are real; the contracts, the administrators (ADC A to ADC G) and the link between them are not.
