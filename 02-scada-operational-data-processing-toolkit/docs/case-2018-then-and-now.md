# SCADA data filter: 2018 and today

Spanish version: [case-2018-then-and-now.es.md](case-2018-then-and-now.es.md).

The two versions are in separate folders: the 2018 filter in [`version-2018-excel-filter/`](../version-2018-excel-filter/) and today's analyzer in [`version-today-analyzer/`](../version-today-analyzer/).

## 2018: what I built

*Evidence: historical, my own work in 2018. The original workbook was not kept; this section describes it, and the reconstruction in the next section recreates its method on public data.*

**Problem.** The SCADA system of a reverse-osmosis (RO) plant and of a wastewater plant run for the same client exported its data as an unformatted Excel file with millions of records. The process engineers filtered those records by hand to review membrane condition, and the work took about a week.

**What I built.** An Excel filter driven by a macro box: one button loaded the raw file, a list set the interval in minutes or hours, and Accept returned a new sheet with every analysis variable at fixed time marks (for example every 10 minutes or every hour). I also automated, with macros, an executive summary dashboard that structured the data for analysis.

**Variables.** RO plant: pH, temperature, conductivity, turbidity, TDS, inlet flow and cumulative flow. Wastewater plant: BOD5, COD, TSS, total phosphorus, TKN, coliforms, dissolved oxygen, settleable solids, MLVSS, MLSS, SVI and F/M ratio, among others. A priority table ranked the indicators, with conductivity and TDS as critical.

**Who used it.** The plant's process engineers plotted the output; the process engineer and the head of processes used it to decide whether to clean or replace membranes. The dashboard was used by O&M management: managers, heads and process engineers.

**Result.** Filtering went from about a week of manual work to 10 to 15 minutes.

## The recreation

*Evidence: reconstruction on public data.*

The same method (one row per exact time mark) is rebuilt in Python, `scada_toolkit.filter.select_exact`, and in VBA. The recreation covers the RO plant only; the wastewater variables were not recreated. Data: NREL, *Experimental Wave Desalination Data* (2025), a seawater RO membrane read every 0.25 s, licence CC BY 4.0 (see [data/README.md](../data/README.md)).

- 240,041 readings reduce to 119 marks of 10 minutes and 20 of one hour, all complete.
- In the runs recorded for this case, reading the export took 1.4 to 2.1 seconds and each filter under half a second, on a cloud development machine. Times depend on the machine.
- The output workbook has one sheet per interval, as in 2018, and adds the chart that the engineers used to make themselves from it: [`version-2018-excel-filter/output-2018-exact-marks.xlsx`](../version-2018-excel-filter/output-2018-exact-marks.xlsx), made by `python -m scada_toolkit.exact_workbook`.
- The macro box is recreated in [`version-2018-excel-filter/scada-reconstructed-workbook.xlsm`](../version-2018-excel-filter/scada-reconstructed-workbook.xlsm): a **Load file** button, hour and minute lists, an optional time window and an **Accept** button that creates the filtered sheet. It is a panel on a sheet, with the same VBA filtering code as the project. See [version-2018-excel-filter/BUILD.md](../version-2018-excel-filter/BUILD.md).

![The macro panel: Load file and Accept buttons, hour and minute boxes, optional time window and a status box](../version-2018-excel-filter/panel-2018-recreation.png)

![The first marks of the 10-minute sheet in a table, with feed pressure and permeate flow over the run](../version-2018-excel-filter/output-2018-exact-marks.png)

## Today: what I would change

*Evidence: prototype on public data (`scada_toolkit.ro_kpis`, `scada_toolkit.cleaning_rule`).*

**1. Summarise the whole window, not one reading.** An exact mark keeps one instant and drops the rest of the window. In the NREL data, the median absolute gap between permeate flow at the mark and its 10-minute window mean ranges from 6 % to 44 % by test type, and reaches 85 % in the worst window. These laboratory tests vary the feed on purpose, so the figures show the risk of the method rather than its error in the 2018 plant. The new version returns mean, minimum, maximum and coverage for each window.

**2. Show data quality instead of hiding it.** Each window reports the share of readings it has and any values out of range. In NREL, for example, reject pressure reads above feed pressure in 99 % of readings. Pressure cannot rise along a membrane, so this points to a sensor or calibration offset that the source does not document. The pressure drop of that membrane cannot be computed, and the tool says so instead of returning a number.

**3. Normalise before deciding.** Permeate flow and salt passage change with pressure and temperature even when the membrane does not. With ASTM D4516-style normalisation, the coefficient of variation of permeate flow across the 88 valid windows (of 119) falls from 15.9 % to 4.9 %, and that of salt passage from 24.1 % to 13.1 %. Windows with under 80 % of their readings or under 10 bar of net driving pressure are left out, and the baseline is the median of the first three valid windows. Salt passage is normalised through the salt permeability computed reading by reading, my approximation of the standard's method. The remaining variation is the part that pressure and temperature do not explain. It is the signal worth following, but in these short laboratory tests it should not be read as membrane ageing: the salt-passage alerts appear in one test type only, and the data cannot show why. Workbook: [`version-today-analyzer/output-today-ro-indicators.xlsx`](../version-today-analyzer/output-today-ro-indicators.xlsx).

![Measured and normalised permeate flow and salt passage over the 88 valid windows; the normalised lines are much flatter](../version-today-analyzer/output-today-ro-indicators.png)

**4. Measure the cleaning rule before trusting it with the decision.** I tested the common rule "clean when normalised differential pressure rises 15 %" against the log of an anonymised industrial seawater desalination plant with 18 real cleanings (ESWRT, Su 2026). In the 7 days before 12 of the 15 cleanings with data, the median pressure rise was above the threshold. But the rule was also on half of all days, and only 7 of its 17 alert episodes ended in a cleaning (41 % precision). An episode joins alert days less than 14 days apart, and it counts as ending in a cleaning when one falls between 3 days before its start and 21 days after its end. The deposit's own analysis reaches the same view: on this plant, generic 10 to 15 % thresholds are on 47 to 65 % of the time, and the author recommends a threshold calibrated for each plant and reported with how often it is right.

My proposal is not to let a rule decide. It is to give the process engineer normalised indicators and a record of how often each rule has been right on the plant's own history. With one plant tested, the precision figures here do not transfer to another plant.

| Threshold | Days the rule is on | Alert episodes | Ending in a cleaning | Precision |
|---|---|---|---|---|
| 10 % | 72 % | 13 | 4 | 31 % |
| 15 % | 50 % | 17 | 7 | 41 % |
| 20 % | 31 % | 15 | 7 | 47 % |

![Normalised differential pressure rise per train, with the 15 % threshold and the dates of the real cleanings](../version-today-analyzer/cleaning-rule-eswrt.png)

## Reproduce

```bash
cd 02-scada-operational-data-processing-toolkit
pip install -r requirements.txt
export PYTHONPATH=src
python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz version-2018-excel-filter/output-2018-exact-marks.xlsx
python -m scada_toolkit.ro_kpis data/nrel_export.csv.gz version-today-analyzer/output-today-ro-indicators.xlsx
python -m scada_toolkit.cleaning_rule data/eswrt
python -m scada_toolkit.views    # the PNG views, in each version folder
```

The 2018 output workbook is in [`version-2018-excel-filter/`](../version-2018-excel-filter/) and today's in [`version-today-analyzer/`](../version-today-analyzer/), so both can be downloaded and opened without running anything. GitHub does not preview Excel files, so the images above show what they hold.

## Sources

- Sitterley, K., Jenne, S. and Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository, submission 649, National Renewable Energy Laboratory. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Data CC BY 4.0, code MIT.
- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data*.
