# Today's version: SCADA analyzer for reverse osmosis

Spanish version: [README.es.md](README.es.md). 2018 version: [`../version-2018-excel-filter/`](../version-2018-excel-filter/).

A web page that takes the raw export of an RO plant's SCADA and returns what the 2018 filter did not: a summary of each whole window instead of one reading per mark, the data quality of each window, permeate flow and salt passage normalised with ASTM D4516, and alerts with adjustable thresholds. It also measures a cleaning rule against the real cleanings of one plant, with a fixed threshold and with control charts (Shewhart, EWMA and CUSUM), and exports the results to Excel. The file is processed in the browser and is not sent to any server. The page is in Spanish.

## Files

| File | What it holds |
|---|---|
| [`index.html`](index.html) | The analyzer page. |
| [`motor.js`](motor.js) | Calculation engine: file reading, column detection, normalisation, windows and control charts. |
| [`eswrt.json`](eswrt.json) | Log the page loads (ESWRT): per train, the daily normalised DP and the three daily indicators (flow, salt passage and DP), plus the 18 real cleanings. |
| [`build_eswrt_json.py`](build_eswrt_json.py) | Rebuilds `eswrt.json` from [`../data/eswrt/`](../data/eswrt/). |
| [`output-today-ro-indicators.xlsx`](output-today-ro-indicators.xlsx) | Normalised indicators per window on the public NREL export, made by `scada_toolkit.ro_kpis`. |
| `output-today-ro-indicators.png`, `cleaning-rule-eswrt.png` | Views of the indicators and of the cleaning rule, made by `scada_toolkit.views`. |

![Measured and normalised permeate flow and salt passage over the 88 valid windows; the normalised lines are much flatter](output-today-ro-indicators.png)

![Normalised differential pressure rise per train, with the 15 % threshold and the dates of the real cleanings](cleaning-rule-eswrt.png)

## How to use it

Browsers do not let a page opened from disk read other files, so serve the project folder:

```bash
cd 02-scada-operational-data-processing-toolkit
python -m http.server 8000
```

Then open <http://localhost:8000/version-today-analyzer/>.

1. The page loads the public NREL export from [`../data/nrel_export.csv.gz`](../data/) as an example.
2. To analyse another plant, load its CSV or Excel export. The page recognises the columns by name, in Spanish or English, and proposes the units and the date format. If a column is not recognised, the page says which one is missing.
3. The **Intervalo** (interval) is typed in, in minutes, hours or days. At 1 day or more, the section **Tendencia de 2 años con el intervalo elegido** applies that interval to the ESWRT log (3 trains, 772 days, 332 with data per train, 18 cleanings): permeate flow, salt passage and differential pressure, each as the worsening against the reference of its cycle between cleanings. With 15-day windows and 80 % minimum coverage, 18 of 52 windows per train are valid, because the continuous daily record starts around day 495.
4. Move the thresholds to see their effect, and use **Exportar a Excel** for the results. No cell in the workbook is left empty: where there is no figure, the cell says why, for example «no aplica: ventana cobertura baja». The fonts and the Excel library load from the internet.

## Results on public data

*Measured with the files in this repository.*

- NREL export: 240,041 readings form 119 windows of 10 minutes, of which 88 are valid. Normalising lowers the coefficient of variation between windows from 15.9 % to 4.9 % in permeate flow and from 24.1 % to 13.1 % in salt passage. These are the same figures as `scada_toolkit.ro_kpis`.
- ESWRT plant log, rule "clean when normalised DP rises 15 %": 7 of its 17 alerts end in a recorded cleaning (41 %).
- Out-of-sample test (calibration on days 488 to 629, test on days 630 to 771, 6 cleanings): the fixed 15 % rule reaches 40 % precision, against 30 % for an alert at random, and warns in the 7 days before 6 of 6 cleanings. The control charts reach 31 % to 36 %.

*Interpretation.* On this plant, control charts did not beat the fixed rule. With 6 test cleanings, a difference of a few points is not conclusive, and one plant does not say how the rules behave in another.

## Code and tests

The Python modules of this version are `ro_kpis` (normalised indicators), `cleaning_rule` (rule against real cleanings) and `views` (images), in [`../src/scada_toolkit/`](../src/scada_toolkit/). `tests/test_web_analyzer.py` checks that `eswrt.json` matches the public log and that every file the page loads exists. `tests/js/motor.test.js` tests the page's engine, `motor.js`, with Node: the reader, column detection, the NREL figures above, the cleaning rule and the out-of-sample test. `tests/test_motor_js.py` runs those tests in CI.

## Methods and sources

- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data*. Temperature factor of DuPont FilmTec (reference 25 °C); NaCl osmotic pressure by van 't Hoff.
- ISO 7870-2:2023 (Shewhart charts), ISO 7870-4:2021 (cumulative sum charts) and ISO 7870-6:2024 (EWMA charts). Montgomery, D. C., *Introduction to Statistical Quality Control*, 8th edition, Wiley.
- Sitterley, K., Jenne, S. and Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. NREL, MHKDR submission 649. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Data CC BY 4.0.
