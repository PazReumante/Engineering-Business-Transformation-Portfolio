# Data

Three files feed the case: two OSHA extracts for K10 and K11, and `agencies_2019.csv` for K08 and K09.

## OSHA Form 300A, 2019

`osha_300a_2019_selected.csv` holds seven rows, one per contract, taken unchanged from OSHA's public file of work injury and illness summaries for calendar year 2019. `osha_300a_2019_sector.csv` holds one row with the totals of the 100 establishments of step 3 below; their rates are the goals of K10 and K11.

### Source and licence

- Publisher: U.S. Department of Labor, Occupational Safety and Health Administration (OSHA).
- Dataset: Injury Tracking Application (ITA), Form 300A summary data, calendar year 2019, file `ITA Data CY 2019.csv` (84,468,579 bytes, SHA-256 `2c6c51b520cdd40a2aa5b01381528b7baa5c8780f02c0ca1fd2dc37751f196ec`).
- Licence: a work of the US federal government, with no US copyright (17 U.S.C. § 105).

### Selection rule

1. Keep the establishments with NAICS code 221320 (sewage treatment facilities): 366 in the file.
2. Keep those with at least 100,000 hours worked in the year: 101.
3. Leave out the establishments of the author's employers, under the portfolio rule of publishing no data about them: 100. The list of OSHA identifiers is in `src/bpa/extract.py`; no name appears in the repository.
4. Choose seven by hand, one per contract: each record names one treatment plant run by a public agency, and has at least one case with days away from work.

`PYTHONPATH=src python -m contract_kpis --select "ITA Data CY 2019.csv"` repeats the extraction and the sector totals. It fails if a chosen plant is missing or appears twice, or if a count is not a whole number.

| Contract | OSHA establishment | Plant | State |
|---|---|---|---|
| A | 300468 | Stickney Water Reclamation Plant | IL |
| B | 311380 | OCSD Plant 1 | CA |
| C | 307628 | Joint Water Pollution Control Plant | CA |
| D | 568070 | LASAN-Hyperion Water Reclamation Plant | CA |
| E | 300454 | Calumet Water Reclamation Plant | IL |
| F | 426573 | Metro Plant | MN |
| G | 558567 | Upper Occoquan Service Authority | VA |

### Columns

The fifteen columns keep OSHA's names. Counts are written as whole numbers; OSHA writes them with two decimals.

| Column | Meaning | Used for |
|---|---|---|
| `establishment_id` | OSHA's establishment identifier | Link to the contract |
| `establishment_name`, `company_name`, `city`, `state`, `zip_code` | Who filed the record and where | Reference |
| `naics_code`, `year_filing_for` | Industry code and year | Selection |
| `annual_average_employees` | Average number of employees in the year | Reference |
| `total_hours_worked` | Hours worked by all employees in the year | Denominator of K10 and K11 |
| `total_deaths` | Deaths | Reference |
| `total_dafw_cases` | Cases with days away from work | Numerator of K10 |
| `total_djtr_cases`, `total_other_cases` | Cases with job transfer or restriction, and other recordable cases | Reference |
| `total_dafw_days` | Days away from work, at most 180 per case | Numerator of K11 |

### Sector totals

`osha_300a_2019_sector.csv` adds up the four columns below over the 100 establishments of step 3. The seven plants are part of the 100.

| Column | Total |
|---|---|
| `establishments` | 100 |
| `total_hours_worked` | 32,593,896 |
| `total_dafw_cases` | 280 |
| `total_dafw_days` | 14,185 |

Frequency rate: 280 x 1,000,000 / 32,593,896 = 8.6. Severity rate: 14,185 x 1,000,000 / 32,593,896 = 435.2.

## K08 and K09: `agencies_2019.csv`

One row per contract and KPI (14 rows): `contract`, `kpi`, `numerator`, `denominator`, `source_es`, `source_en` and `reason`. A row has a numerator, a denominator and their source, or no figure and a `reason`; today every row has a figure.

- **K08:** NACWA (National Association of Clean Water Agencies), Peak Performance Awards 2020, which cover calendar year 2019: [Gold list](https://www.nacwa.org/docs/default-source/awards-library/peak/peak-annual/2020-peak-gold-winners.pdf) and [Platinum list](https://www.nacwa.org/docs/default-source/awards-library/peak/peak-annual/2020-peak-platinum-winners.pdf). Gold means no permit violation in the year; Platinum, 100 % compliance for five years in a row or more. All seven plants are on one of the lists, and each award is recorded as 12 of 12 months within limits. The source column names the award and the plant as NACWA lists it.
- **K09:** OSHA inspections opened at each plant from 2015 to 2019, read one by one in OSHA's establishment search (osha.gov, Establishment Search, inspection detail pages). Numerator: current citation items in closed cases. Denominator: current citation items issued; items OSHA deleted do not count. The source column names each inspection and the dates its citations were issued and its case was closed. A plant with no citation item in those years is recorded as 0 of 0: A had one inspection with no violations, and F and G had none. OSHA data comes from the US federal government and has no copyright in the US (17 U.S.C. § 105).
