# Contract KPI scorecard

Spanish version: [README.es.md](README.es.md). Part of [Business Process Automation](../README.md) (BPA-04).

In 2018 and 2019, at a water treatment company whose name is kept confidential, I designed a monthly KPI file for the operation and maintenance contracts and fed it every month. My direct manager, the deputy manager of O&M, used it to evaluate each contract administrator month by month and over the year. The file was lost. This case rebuilds it in two versions: one faithful to the 2019 workbook, and one as I would build it today.

## Two versions

| Folder | What it holds | Evidence label |
|---|---|---|
| [`version-2019-excel-dashboard/`](version-2019-excel-dashboard/README.md) | Excel workbook with macros and the 2019 structure: a dashboard that links to seven contract sheets, each with its administrator and its KPIs, all fed by formulas from one master sheet, with buttons to move between sheets and to load the month's data | Rebuilt on public data |
| [`version-today-pipeline/`](version-today-pipeline/README.md) | Long table, validation and Python code that build the same KPIs, and a self-contained HTML dashboard | Today's improvement, on public data |

How the original file worked and how it was used is **original work**, told by me; the original file was lost.

![Frequency and severity rates of the seven contracts in 2019, each with the portfolio rate as a dashed line](version-today-pipeline/dashboard-today.png)

## The original design: eleven KPIs

The original file had ten KPIs in five areas: revenue, costs, maintenance, compliance with the integrated management system (SGI) and safety. Its SGI KPI covered two things, the normalisation plan and the samples within limits, so the reconstruction defines eleven, K01 to K11. They were used to assess each contract administrator month by month and over the year.

| Code | Area | KPI | Formula | Frequency | In this case |
|---|---|---|---|---|---|
| K01 | Revenue and costs | Revenue vs. budget | Actual revenue / budgeted revenue x 100 | Monthly and year to date | No |
| K02 | Revenue and costs | Costs vs. budget | Actual costs / budgeted costs x 100 | Monthly and year to date | No |
| K03 | Revenue and costs | EBITDA margin vs. contract P&L | EBITDA / revenue x 100 | Monthly and year to date | No |
| K04 | Maintenance | Preventive maintenance plan compliance | Preventive maintenance tasks done / scheduled x 100 | Monthly | No |
| K05 | Maintenance | Critical equipment availability | Available hours / hours in the period x 100 | Monthly | No |
| K06 | Maintenance | Work order closure | Work orders closed / created x 100 | Monthly | No |
| K07 | SGI | Normalisation plan compliance | Average completion of the plan's three components, in % | Monthly | No |
| K08 | SGI | Samples within limits | Samples within the limit / samples analysed x 100 | Monthly | Yes |
| K09 | SGI | Findings closure | Findings closed / opened x 100, and actions open for more than 60 days | Monthly | Yes |
| K10 | Safety | Frequency rate | Cases with days away x 1,000,000 / hours worked | Monthly | Yes |
| K11 | Safety | Severity rate | Days away x 1,000,000 / hours worked | Monthly | Yes |

## The four KPIs of the case

This case publishes only the KPIs that each plant's public records can feed, and keeps their original codes:

| Code | KPI | Formula | Goal | Data |
|---|---|---|---|---|
| K08 | Samples within limits | Samples within the limit / samples analysed x 100 | 100 % | NACWA awards 2020, which cover 2019 |
| K09 | Findings closure | Citation items closed / citation items issued x 100 | 100 % | OSHA inspections of each plant, 2015 to 2019 |
| K10 | Frequency rate | Cases with days away x 1,000,000 / hours worked | 8.6 or less | OSHA Form 300A 2019 |
| K11 | Severity rate | Days away x 1,000,000 / hours worked | 435.2 or less | OSHA Form 300A 2019 |

Finance (K01 to K03), maintenance (K04 to K06) and the normalisation plan (K07) are left out of the case. The agencies publish their finances for the whole agency, not for each plant, and maintenance and the normalisation plan are the operator's internal records. I looked for budgets, work orders and certifications of the seven plants and their agencies, and none publishes these figures per plant for 2019. Keeping them with a formula and no figure adds nothing, and filling them with made-up values would not be true.

Where each goal comes from:

- **K08:** [40 CFR 122.41(a)](https://www.law.cornell.edu/cfr/text/40/122.41): the discharge permit requires compliance with all its conditions.
- **K09:** the 100 % means that every finding issued is closed. In the original design, the company's training material for contract administrators, which I reviewed, also sets 60 days as the longest an action may stay open; only this summary is published (**inspected artefact**). OSHA inspections do not record that deadline, so the case does not measure it.
- **K10, K11:** the 2019 rate of the 100 wastewater establishments (NAICS 221320) with 100,000 hours or more in the same OSHA file, leaving out those of my employers (280 cases and 14,185 days in 32,593,896 hours), the group the seven plants were chosen from.

## Data

The seven contracts, A to G, are seven US wastewater treatment plants, one per contract. Sources, columns and licences are in [`data/README.md`](data/README.md).

- **K08:** all seven plants received a NACWA Gold or Platinum award in 2020 for their permit compliance in 2019. Gold means no violation in the year; Platinum, 100 % compliance for five years in a row or more. Each award is recorded as 12 of 12 months within limits, so all seven meet the goal.
- **K09:** the OSHA inspections opened at each plant from 2015 to 2019, from OSHA's establishment search. B, C, D and E had 1, 2, 3 and 2 citation items, and their cases are closed: 100 %. A had one inspection with no violations, and F and G have no inspections in OSHA's search: there was nothing to close, so they show *Sin hallazgos (0 de 0)* (no findings, 0 of 0) and are not rated. The portfolio adds up to 8 of 8 citation items closed.
- **K10, K11:** the records each plant filed with OSHA for 2019 (Form 300A).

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
| Goal (2019 sector) | 8.6 or less | 435.2 or less |

B, C, F and G meet both safety goals; A, D and E meet neither. Contract C sits exactly on the frequency goal (8.6).

Rates are per million hours worked. The portfolio rate is the sum of numerators over the sum of denominators (45 cases x 1,000,000 / 4,336,782 hours), not the average of the seven rates, which would be 10.1.

## How to run it

From `04-business-process-automation`:

```bash
pip install -r requirements.txt
PYTHONPATH=src python -m contract_kpis                                # rebuilds both versions from data/
PYTHONPATH=src python -m contract_kpis --select "ITA Data CY 2019.csv"  # first rebuilds data/ from OSHA's national file
python -m pytest -q tests/test_contract_kpis.py
```

The code is in [`../src/contract_kpis/`](../src/contract_kpis/): `catalogue` (the four KPIs), `sources` (OSHA extract), `agencies` (K08 and K09 figures), `pipeline` (long table, validation, portfolio), `workbook_2019` (Excel), `vba_build` (VBA project of the macros) and `dashboard` (HTML and PNG).

## Limits

- The 2019 file was monthly. OSHA publishes one figure per plant and year, so K10 and K11 are annual here.
- OSHA counts injuries and illnesses with days away from work, and caps days away at 180 per case. Its rates are not comparable with the ones the original file reported.
- K08 reads NACWA's yearly award, not each sample: a Gold or Platinum award stands for every sample of the year within the permit.
- The plants are real; the contracts, the administrators (ADC A to ADC G) and the link between them are not.
