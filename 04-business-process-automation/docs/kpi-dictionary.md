# BPA-01: KPI dictionary for plant compliance and safety

- **Project:** BPA (Business Process Automation)
- **Version:** 1.0. It replaces version 0.3, which defined KPIs for seven contracts with design data.
- **Evidence label:** rebuilt on public data. The KPIs come from my experience in operations and maintenance reporting; the figures come from public EPA and OSHA records ([data sources](../data/README.md)).
- **Spanish version:** [kpi-dictionary.es.md](kpi-dictionary.es.md)

## 1. Purpose and scope

The dictionary fixes, for each KPI, its formula, numerator, denominator, unit, granularity, period, source columns and exceptions, so that every figure BPA-02 writes to [`kpi_values.csv`](../data/kpi_values.csv) can be recomputed by hand from the source rows.

It covers two questions an operations manager of several plants answers every month: does each plant meet its discharge permit and report on time, and how often and how seriously are people hurt at work. Two public sources answer them with different structures:

| Source | Unit of analysis | Period | Scope |
|---|---|---|---|
| EPA discharge monitoring reports (DMR) | One reported value: permit, outfall, parameter, statistic and monitoring period | US fiscal year (October to September) | 23 sanitary treatment plants of Nevada, FY2013 to FY2019 |
| OSHA Form 300A | One establishment's annual summary | Calendar year | 863 US water supply and sewage treatment establishments (NAICS 2213), 2019 |

Version 0.3 also covered tickets, preventive maintenance, deliverables and billing. No public dataset records those processes for real plants, so they are out of scope in version 1.0.

## 2. Conventions

- Every ratio is computed exactly from whole-number counts; it is rounded only when written, to one decimal, half up.
- A KPI with a denominator of 0 is not written. No cell in `kpi_values.csv` is empty.
- Granularity: **plant** (an EPA permit or an OSHA establishment), **naics** (OSHA industry code) and **portfolio** (all plants of the source).
- An EPA monitoring period belongs to the fiscal year in which it ends.

## 3. Aggregation rule

A ratio KPI for a group of plants is the sum of the numerators over the sum of the denominators. It is never the average of the plants' ratios, because the average gives a plant with 9 values the same weight as one with 376.

Worked example, KPI-01 in FY2017. Nineteen plants had enforceable limits with values that year. One of them, NV0023574, met 0 of its 9 limited values; the other eighteen met between 80.0 % and 100 %.

| Method | Result |
|---|---|
| Sum of numerators over sum of denominators: 2,891 of 2,961 values | **97.6 %** |
| Average of the 19 plant ratios | 91.9 % |

The average understates the portfolio by 5.7 points because of a plant with 0.3 % of the values. `test_portfolio_is_weighted_not_averaged` checks both figures.

## 4. KPI catalogue

### KPI-01: Effluent limit compliance

| Field | Definition |
|---|---|
| Question | Of the values that had to meet a limit, how many met it? |
| Formula | numerator / denominator × 100 |
| Denominator | Values with an enforceable limit (`LIMIT_TYPE_CODE` = `ENF` and a limit value) and a reported value |
| Numerator | Those values without an effluent violation (`E90`) |
| Unit and granularity | % by plant and fiscal year, and portfolio |
| Exceptions | Alert limits (`ALR`) are left out: by EPA's definition they never cause a violation. Values reported only, with no limit, are left out. |

### KPI-02: On-time reporting

| Field | Definition |
|---|---|
| Question | Of all the values a permit required, how many reached EPA on time? |
| Formula | numerator / denominator × 100 |
| Denominator | Every monitoring value of the plant in the period |
| Numerator | Values received with `DAYS_LATE` = 0 (an empty field counts as 0), with a value or a NODI code, and without a non-receipt violation (`D80` or `D90`) |
| Unit and granularity | % by plant and fiscal year, and portfolio |
| Exceptions | None. A value never received counts in the denominator only. |

### KPI-03: Measurement coverage

| Field | Definition |
|---|---|
| Question | When there was something to measure, was it measured? |
| Formula | numerator / denominator × 100 |
| Denominator | Values whose NODI code does not say the measurement was not required: `C` no discharge, `9` conditional monitoring not required, `7` no influent, `2` operation shutdown, `F` insufficient flow |
| Numerator | Those with a reported value, or with NODI `B` (below detection limit) or `Q` (not quantifiable), which mean the sample was analysed |
| Unit and granularity | % by plant and fiscal year, and portfolio |
| Exceptions | Codes such as `E` failed to sample, `D` lost sample or `G` equipment failure stay in the denominator: the measurement was due and was not made. |

### KPI-04: Lost-time case frequency

| Field | Definition |
|---|---|
| Question | How many injuries or illnesses kept people away from work, per million hours worked? |
| Formula | `total_dafw_cases` × 1,000,000 / `total_hours_worked` |
| Unit and granularity | Cases per 1,000,000 h, by establishment, NAICS code and portfolio, 2019 |
| Exceptions | A summary with no hours is rejected by the ETL and does not count. So is one with more hours than the largest workforce of its size band could work in a year: 19 people × 8,760 h in band 1, 249 × 8,760 h in band 2. Four 2019 summaries fail that test. |

### KPI-05: Lost-time severity

| Field | Definition |
|---|---|
| Question | How many workdays were lost, per million hours worked? |
| Formula | `total_dafw_days` × 1,000,000 / `total_hours_worked` |
| Unit and granularity | Days per 1,000,000 h, by establishment, NAICS code and portfolio, 2019 |
| Exceptions | As KPI-04. |

### KPI-06: Recordable case frequency

| Field | Definition |
|---|---|
| Question | How many recordable injuries or illnesses of any kind, per million hours worked? |
| Formula | (`total_dafw_cases` + `total_djtr_cases` + `total_other_cases`) × 1,000,000 / `total_hours_worked` |
| Unit and granularity | Cases per 1,000,000 h, by establishment, NAICS code and portfolio, 2019 |
| Exceptions | As KPI-04. |

## 5. Portfolio results

EPA, 23 sanitary plants of Nevada:

| Fiscal year | KPI-01 | KPI-02 | KPI-03 |
|---|---|---|---|
| FY2013 | 99.6 % (1,344 / 1,350) | 73.9 % (8,242 / 11,147) | 99.4 % (7,109 / 7,152) |
| FY2014 | 99.9 % (1,350 / 1,352) | 87.1 % (9,472 / 10,874) | 99.7 % (7,086 / 7,108) |
| FY2015 | 99.4 % (1,394 / 1,403) | 88.7 % (9,976 / 11,246) | 99.1 % (7,455 / 7,522) |
| FY2016 | 99.9 % (2,174 / 2,176) | 89.9 % (12,847 / 14,288) | 93.7 % (9,286 / 9,912) |
| FY2017 | 97.6 % (2,891 / 2,961) | 88.9 % (15,695 / 17,656) | 96.6 % (11,901 / 12,314) |
| FY2018 | 97.8 % (2,949 / 3,015) | 91.9 % (16,164 / 17,583) | 93.3 % (12,206 / 13,084) |
| FY2019 | 98.3 % (2,802 / 2,850) | 93.2 % (16,202 / 17,381) | 94.6 % (12,101 / 12,786) |

OSHA, 2019, 134,485,984 hours worked:

| Scope | KPI-04 | KPI-05 | KPI-06 |
|---|---|---|---|
| NAICS 221310, water supply and irrigation | 11.7 | 338.7 | 25.3 |
| NAICS 221320, sewage treatment | 9.5 | 454.5 | 24.9 |
| Portfolio | 11.1 (1,487 cases) | 372.7 (50,121 days) | 25.2 (3,390 cases) |

## 6. Quality check on EPA's violation flag

KPI-01 uses EPA's `E90` flag. BPA-02 also recomputes every enforceable limit from the value, the operator and the limit, and compares the two (`kpis.limit_check`):

| Result | Values |
|---|---|
| Flag and recomputation agree | 15,063 |
| `E90` set but the value meets the limit as written | 10 |
| The value breaks the limit as written but no `E90` is set | 34 |

The 44 differences are 0.3 % of the values checked. They are kept as EPA published them. The check counts them so that an analyst can review them against the permit before relying on a single plant's figure.

## 7. Traceability

| KPI | Code | Test |
|---|---|---|
| KPI-01 to KPI-03 | `kpis.compute_epa` | `test_kpi01_matches_an_independent_count`, `test_portfolio_is_weighted_not_averaged` |
| KPI-04 to KPI-06 | `kpis.compute_osha` | `test_osha_rates` |
| Rounding | `Kpi.present` | `test_rounding_half_up` |
| Violation flag check | `kpis.limit_check` | `test_limit_check` |
