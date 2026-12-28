# Data

Two public extracts feed BPA-02, and the pipeline writes two result files next to them. All four are real records: none is generated.

| File | What it holds | Rows |
|---|---|---|
| `epa_dmr_nv_fy2013_2019_sanitary.csv.gz` | Monthly discharge monitoring values of the 23 sanitary treatment plants of Nevada with an NPDES permit, fiscal years 2013 to 2019 | 100,185 |
| `osha_300a_2019_naics2213.csv` | Annual injury and illness summaries of US water supply and sewage treatment establishments (NAICS 2213), calendar year 2019 | 867 |
| `load_report.csv` | Load and reconciliation of each source, written by `python -m bpa run` | 2 |
| `kpi_values.csv` | KPI-01 to KPI-06 by plant, industry code and portfolio, written by `python -m bpa run` | 2,955 |

`PYTHONPATH=src python -m bpa extract --epa-dir DIR --osha-csv FILE` rebuilds both extracts from the files the publishers distribute, and fails if a file's SHA-256 differs from the one recorded below. Both extracts are written the same way every time, so a rebuild can be compared byte for byte.

## EPA: discharge monitoring reports (DMR), Nevada

### Source and licence

- Publisher: U.S. Environmental Protection Agency (EPA), ECHO (Enforcement and Compliance History Online).
- Dataset: [ICIS-NPDES Permit Limit and Discharge Monitoring Report (DMR) Datasets](https://echo.epa.gov/node/552), by state and fiscal year. Files `NV_FY2013_NPDES_DMRS.csv` to `NV_FY2019_NPDES_DMRS.csv`, downloaded on 21-12-2026.
- Field definitions: [ICIS-NPDES DMR Summary and Data Element Dictionary](https://echo.epa.gov/node/206) and [DMR NODI codes](https://www.epa.gov/system/files/documents/2022-10/EPA%20DMR%20NODI%20CODES.pdf).
- Licence: a work of the US federal government, with no US copyright (17 U.S.C. § 105).

| File | Rows | SHA-256 |
|---|---|---|
| `NV_FY2013_NPDES_DMRS.csv` | 13,314 | `b8726aee6b951da46f992dac251c95f7937cc7513a1084a223cf528b166fd7f3` |
| `NV_FY2014_NPDES_DMRS.csv` | 14,050 | `061a02c85a3a7c11f60a824910b6a70c2f8ce1881a1cdc3546f878027981e420` |
| `NV_FY2015_NPDES_DMRS.csv` | 18,280 | `488c313bb25f0c236d4af14da764d46676d48711ea41823de5da909ee7eaed93` |
| `NV_FY2016_NPDES_DMRS.csv` | 26,956 | `1158d58020965afd5520d9b69ca74597b961bc050720c5a8fac55fbad06d98f3` |
| `NV_FY2017_NPDES_DMRS.csv` | 35,585 | `70c42f8891d9227e084c0a2742547a2ad0a8f334cc6f81a5e2e36c73cf716f09` |
| `NV_FY2018_NPDES_DMRS.csv` | 34,699 | `a7d6b70e018f6c33c5672354e837bf4a3ca99e35181a2083a68a271958eb4e9e` |
| `NV_FY2019_NPDES_DMRS.csv` | 34,209 | `967dd9a42149cb7c8ce213dbd2c35c287fe77bf3f25b4c0bcff2072c995174c1` |

The seven files hold 177,093 rows from 103 permits. A fiscal year runs from October to September and is named after the year it ends: FY2013 covers the periods that end between 31-10-2012 and 30-09-2013.

### Selection rule

1. Keep every permit that reports 5-day biochemical oxygen demand (`PARAMETER_DESC` starting with `BOD, 5-day`). That parameter marks a sanitary treatment plant: 23 permits.
2. Keep every row of those permits, for every parameter: 100,185 rows.
3. Keep 19 of the 57 columns, with their values unchanged.

The DMR file already carries the permit limit on each row, so EPA's separate limits files are not needed.

### Columns

| Column | Meaning |
|---|---|
| `EXTERNAL_PERMIT_NMBR` | Permit number; one permit per plant |
| `PERM_FEATURE_NMBR`, `LIMIT_SET_DESIGNATOR`, `MONITORING_LOCATION_CODE` | Outfall, limit set and monitoring point |
| `PARAMETER_CODE`, `PARAMETER_DESC` | What is measured |
| `STATISTICAL_BASE_CODE`, `LIMIT_VALUE_TYPE_CODE` | How the value is stated (for example monthly average) |
| `LIMIT_TYPE_CODE` | `ENF` enforceable limit or `ALR` alert limit; alert limits never cause a violation |
| `LIMIT_VALUE_QUALIFIER_CODE`, `LIMIT_VALUE_STANDARD_UNITS`, `STANDARD_UNIT_DESC` | Limit operator, limit value and unit; an empty limit means the value is reported only |
| `MONITORING_PERIOD_END_DATE` | End of the monitoring period (MM/DD/YYYY) |
| `DMR_VALUE_QUALIFIER_CODE`, `DMR_VALUE_STANDARD_UNITS` | Reported value and its qualifier |
| `NODI_CODE` | Reason when no value is reported (for example `C` no discharge, `B` below detection limit) |
| `VALUE_RECEIVED_DATE`, `DAYS_LATE` | When EPA received the value and how many days after the due date |
| `VIOLATION_CODE` | `D80` monitoring value not received, `D90` limited value overdue, `E90` effluent violation |

## OSHA: Form 300A summaries, 2019

### Source and licence

- Publisher: U.S. Department of Labor, Occupational Safety and Health Administration (OSHA).
- Dataset: Injury Tracking Application (ITA), Form 300A summary data, calendar year 2019, file `ITA Data CY 2019.csv` (84,468,579 bytes, SHA-256 `2c6c51b520cdd40a2aa5b01381528b7baa5c8780f02c0ca1fd2dc37751f196ec`). Its rows with NAICS code 2213 were saved unchanged on 18-12-2026 as `osha_ita_300a_2019_naics2213.csv` (920 rows, SHA-256 `9d37fabfe58c094ac4158483fcf369aabf4ca1bb60b14cfbde4a617ae9de33f1`). The extract step accepts either file.
- Field definitions: [OSHA ITA summary data dictionary](https://osha.gov/sites/default/files/summary_data_dictionary.pdf).
- Licence: a work of the US federal government, with no US copyright (17 U.S.C. § 105).

### Selection rule

1. Keep the establishments with a NAICS code starting with 2213: 920 (554 water supply and irrigation, 366 sewage treatment).
2. Exclude 53 establishments, under the portfolio rule of publishing no data about the author's employers. The list of OSHA identifiers is in `src/bpa/extract.py`; no name appears in the repository.
3. Keep 12 of the 31 columns. The establishment and company names, the tax number (EIN) and the address never leave the extract step.

### Columns

| Column | Meaning |
|---|---|
| `establishment_id` | OSHA's establishment identifier |
| `state`, `naics_code` | State and industry code |
| `size` | Size band by peak employment in the year: 1 fewer than 20, 2 from 20 to 249, 3 250 or more |
| `year_filing_for` | Year of the summary |
| `annual_average_employees`, `total_hours_worked` | Average employees and hours worked by all employees |
| `total_deaths` | Deaths |
| `total_dafw_cases`, `total_djtr_cases`, `total_other_cases` | Cases with days away from work, with job transfer or restriction, and other recordable cases |
| `total_dafw_days` | Days away from work |
