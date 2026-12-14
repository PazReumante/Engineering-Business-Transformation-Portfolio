# SCADA data filter: 2018 and today

Spanish version: [case-2018-then-and-now.es.md](case-2018-then-and-now.es.md).

## 2018: what I built

*Evidence: historical (declared). The original workbook was not kept; the facts below are the author's account.*

**Problem.** The SCADA system of a reverse-osmosis (RO) plant and of a wastewater plant run for the same client exported its data as an unformatted Excel file with millions of records. The process engineers filtered those records by hand to review membrane condition, and the work took about a week.

**What I built.** An Excel filter driven by a macro box: one button loaded the raw file, a list set every how many minutes or hours to filter, and Accept returned a new sheet with every analysis variable at fixed time marks (for example every 10 minutes or every hour). I also automated, with macros, an executive summary dashboard that structured the data for analysis.

**Variables.** RO plant: pH, temperature, conductivity, turbidity, TDS, inlet flow and cumulative flow. Wastewater plant: BOD5, COD, TSS, total phosphorus, TKN, coliforms, dissolved oxygen, settleable solids, MLVSS, MLSS, SVI and F/M ratio, among others. A priority table ranked the indicators, with conductivity and TDS as critical.

**Who used it.** The plant's process engineers plotted the output; the process engineer and the head of processes used it to decide whether to clean or replace membranes. The dashboard was used by O&M management: managers, heads and process engineers.

**Result.** Filtering went from about a week of manual work to 10 to 15 minutes.

## The recreation

*Evidence: reconstruction on public data.*

The same method (one row per exact time mark) is rebuilt in Python, `scada_toolkit.filter.select_exact`, and in VBA. The recreation covers the RO plant only; the wastewater variables were not recreated. Data: NREL, *Experimental Wave Desalination Data* (2025), a seawater RO membrane read every 0.25 s, licence CC BY 4.0 (see [data/README.md](../data/README.md)).

- 240,041 readings reduce to 119 marks of 10 minutes and 20 of one hour, all complete.
- Reading the export takes under 2 seconds and each filter under half a second on a laptop.
- The output is a workbook with one sheet per interval and a chart, like the one the engineers received: [`excel/output-2018-exact-marks.xlsx`](../excel/output-2018-exact-marks.xlsx), made by `python -m scada_toolkit.exact_workbook`.
- The macro box is recreated in [`excel/scada-reconstructed-workbook.xlsm`](../excel/scada-reconstructed-workbook.xlsm): a **Load file** button, hour and minute lists, an optional time window and an **Accept** button that creates the filtered sheet. It is a panel on a sheet, with the same VBA filtering code as the project. See [excel/BUILD.md](../excel/BUILD.md).

![The macro panel: Load file and Accept buttons, hour and minute boxes, optional time window and a status box](../assets/panel-2018-recreation.png)

![The first marks of the 10-minute sheet in a table, with feed pressure and permeate flow over the run](../assets/output-2018-exact-marks.png)

## Today: what I would change

*Evidence: prototype on public data (`scada_toolkit.ro_kpis`, `scada_toolkit.cleaning_rule`).*

**1. Summarise the whole window, not one reading.** An exact mark keeps one instant and drops the rest of the window. In the NREL data, permeate flow at the mark differs from its window mean by 6 % to 44 % depending on the test type (median), and by up to 85 % in the worst window. The new version returns mean, minimum, maximum and coverage for each window.

**2. Show data quality instead of hiding it.** Each window reports the share of readings it has and any values out of range. In NREL, for example, reject pressure reads above feed pressure in 99 % of readings, so the pressure drop of that membrane cannot be computed, and the tool says so.

**3. Normalise before deciding.** Permeate flow and salt passage change with pressure and temperature even when the membrane does not. With ASTM D4516-style normalisation, the variation of permeate flow across valid windows falls from 15.9 % to 4.9 %, and that of salt passage from 24.1 % to 13.1 %. What remains is what can point to a change in the membrane. Workbook: [`excel/output-today-ro-indicators.xlsx`](../excel/output-today-ro-indicators.xlsx).

![Measured and normalised permeate flow and salt passage over the 88 valid windows; the normalised lines are much flatter](../assets/output-today-ro-indicators.png)

**4. Measure the cleaning rule before trusting it with the decision.** I tested the common rule "clean when normalised differential pressure rises 15 %" against the real log of an industrial seawater desalination plant with 18 cleanings (ESWRT, Su 2026). The rule was on before 12 of the 15 cleanings with data, but it was also on half of all days, and only 7 of its 17 alert episodes ended in a cleaning (41 % precision). The same deposit reaches a similar conclusion: generic thresholds have to be calibrated for each plant. Today's tool does not replace the process engineer; it gives them normalised indicators and shows how often each rule has been right on their own plant.

| Threshold | Days the rule is on | Alert episodes | Ending in a cleaning | Precision |
|---|---|---|---|---|
| 10 % | 72 % | 13 | 4 | 31 % |
| 15 % | 50 % | 17 | 7 | 41 % |
| 20 % | 31 % | 15 | 7 | 47 % |

![Normalised differential pressure rise per train, with the 15 % threshold and the dates of the real cleanings](../assets/cleaning-rule-eswrt.png)

## Reproduce

```bash
cd 02-scada-operational-data-processing-toolkit
pip install -r requirements.txt
export PYTHONPATH=src
python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz excel/output-2018-exact-marks.xlsx
python -m scada_toolkit.ro_kpis data/nrel_export.csv.gz excel/output-today-ro-indicators.xlsx
python -m scada_toolkit.cleaning_rule data/eswrt
python -m scada_toolkit.views    # the PNG views in assets/
```

Both output workbooks are committed in [`excel/`](../excel/), so they can be downloaded and opened without running anything. GitHub does not preview Excel files, so the images above show what they hold.

## Sources

- Sitterley, K., Jenne, S. and Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository, submission 649, National Renewable Energy Laboratory. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Data CC BY 4.0, code MIT.
- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data*.
