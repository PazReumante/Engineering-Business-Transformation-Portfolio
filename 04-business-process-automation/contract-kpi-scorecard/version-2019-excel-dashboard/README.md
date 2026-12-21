# 2019 version: Excel dashboard with macros

Spanish version: [README.es.md](README.es.md). Today's version: [`../version-today-pipeline/`](../version-today-pipeline/README.md).

The 2019 file was one workbook. A dashboard listed the seven contracts and led to each contract's sheet; each sheet showed the contract administrator's name and the KPIs, and every figure came straight from a master sheet. Its macros moved between those sheets and loaded each month's data into the master sheet. This workbook rebuilds that structure and those two macros from new code, on public OSHA data. The original was lost, so the layout follows my account of it and my own review of this rebuild.

## Files

| File | What it holds |
|---|---|
| [`kpi-scorecard-2019.xlsm`](kpi-scorecard-2019.xlsm) | The macro workbook: **Dashboard**, sheets **Contrato A** to **Contrato G**, **Maestra**, **KPIs** and **Fuentes**. Labels are in Spanish, as in 2019. |
| [`vba/`](vba/) | Source of the two macro modules, `KpiNav.bas` (navigation) and `KpiCarga.bas` (data loading), exactly as stored in the workbook. |
| `dashboard-2019.png` | View of the Dashboard sheet with its values. |

GitHub does not preview Excel files, so the image shows the Dashboard sheet. It is made by `contract_kpis.dashboard`.

![Dashboard sheet: for each of the seven contracts, its administrator, share of KPIs that meet their goal, frequency rate, severity rate, number of KPIs with data and a link to its sheet; below, the general summary with the goal and the value of the eleven KPIs per contract, green when it meets the goal and red when it does not](dashboard-2019.png)

## How the workbook works

- **Maestra** holds one row per contract and KPI (77 rows): contract, KPI code, period, numerator, denominator and source.
- Each **Contrato** sheet shows the administrator (ADC A to ADC G) and the eleven KPIs. Its values are `SUMIFS` formulas over Maestra: numerator x factor / denominator. A KPI without data reads *Sin dato*; one with data and a goal reads *Cumple* or *No cumple*; one with data and no fixed goal reads *Sin meta*; that is K03, whose goal is each contract's own margin. Value and status turn green when the KPI meets its goal and red when it does not. Cell D4 gives the compliance status: the share of KPIs with data and a goal that meet it.
- **Dashboard** has one column per contract: administrator, compliance status, frequency and severity rates, KPIs with data and a link to the sheet. Its *Cartera* column adds numerators and denominators from Maestra. Below, **RESUMEN GENERAL** shows the goal of each KPI and its value in every contract, with the same colors as the contract sheets.
- **KPIs** lists formula, frequency, goal and the source of each goal. **Fuentes** gives the OSHA source, its licence and which plant feeds each contract, and the sector totals behind the safety goals.

## Macros

Excel asks whether to enable macros when the file opens. Without them the formulas and links still work; only the buttons stop.

| Button | Sheet | What it does |
|---|---|---|
| **Cargar datos** | Dashboard | Asks for a CSV file and writes period, numerator, denominator and source into the matching rows of Maestra, then recalculates. It reports in cell A3 how many rows it loaded, how many had no contract or KPI in Maestra and how many had figures that were not numbers. |
| **Hoja maestra** | Dashboard | Opens Maestra. |
| **Dashboard** | each Contrato sheet and Maestra | Goes back to the Dashboard. |
| **Contrato anterior** / **Contrato siguiente** | each Contrato sheet | Moves to the previous or next contract, from G back to A. |

The CSV for **Cargar datos** has one row per contract and KPI. Its columns are found by their header, in English or Spanish: `contract`/`Contrato`, `kpi`/`Código KPI`, `numerator`/`Numerador` and `denominator`/`Denominador` are required; `period`/`Período` and `source`/`Fuente` are optional. Numbers use a dot as decimal separator. The table that today's version writes, [`kpi_long.csv`](../version-today-pipeline/kpi_long.csv), loads as it is.

The macros only read the CSV file the user picks, move between sheets and write into Maestra. They do not run on opening and use no Windows API call, external object, shell command or network access; a test checks that.

## How it is built

`python -m contract_kpis` (from `src/`) writes the workbook with XlsxWriter. The VBA project inside it is built from the files in `vba/` by `contract_kpis.vba_build`, which follows the published file format (MS-OVBA) and needs no Excel. The same input always gives the same file, and a test checks that the committed workbook matches a fresh build.

The workbook is recalculated when it opens. Its values were checked against the Python code by recalculating it in LibreOffice.

## Limits

- Only K10 and K11 have figures, and they are annual. The other nine KPIs have their formula and goal in place and read *Sin dato*: their finance, maintenance and compliance figures are not published per plant.
- The original file's exact formatting, formulas and macro code were not kept, so they are not claimed here.
- The macros were checked by tests on their source and on the project stored in the file, not by running them in Excel. LibreOffice opens the workbook and its values, but it does not run these macros.
