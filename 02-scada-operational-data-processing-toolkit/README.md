# SCADA Operational Data Processing Toolkit

[Español](README.es.md)

In 2018 I built an Excel macro that filtered raw SCADA exports of a reverse-osmosis plant and a wastewater plant to fixed time marks. Filtering that the process engineers did by hand in about a week then took 10 to 15 minutes. This project recreates the reverse-osmosis part of that filter in Python and VBA, runs it on public seawater RO data, and shows what I would add today: window summaries, data-quality flags, normalised indicators and a cleaning rule measured against the real cleanings of one plant.

**Project ID:** SCADA  
**Individual contribution:** my own work at a water treatment company (name kept confidential): I designed and built the original 2018 filter and its executive dashboard. The original files were not kept; everything in this folder is new code.  
**Nature of the work:** reconstruction and prototype of that work, on public plant data (NREL, ESWRT). It contains no client records. Sources and licences: [data/README.md](data/README.md).  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [2018 version](version-2018-excel-filter/README.md) · [Today's version](version-today-analyzer/README.md) · [2018 and today](docs/case-2018-then-and-now.md) ([ES](docs/case-2018-then-and-now.es.md)) · [Exact-mode filter](docs/filter.md) ([ES](docs/filter.es.md)) · [Macro workbook](version-2018-excel-filter/BUILD.md) · [Benchmark](docs/benchmark.md)

## The two versions

The 2018 version and today's version are in separate folders, each with its own README in English and Spanish.

| Folder | What it holds |
|---|---|
| [`version-2018-excel-filter/`](version-2018-excel-filter/) | The 2018 method recreated: the macro workbook, its VBA modules and its output on public NREL data, one reading per time mark. |
| [`version-today-analyzer/`](version-today-analyzer/) | The improvement: a web analyzer that summarises each window, reports data quality, normalises with ASTM D4516 and measures a cleaning rule against real cleanings, plus today's output workbook. |

The Python code in [`src/`](src/), the tests in [`tests/`](tests/) and the public data in [`data/`](data/) serve both versions. GitHub does not preview Excel files, so each workbook has an image of what it holds, made by `scada_toolkit.views`.

**2018: the macro panel, recreated** ([`scada-reconstructed-workbook.xlsm`](version-2018-excel-filter/scada-reconstructed-workbook.xlsm)): load the raw export, choose hours and minutes, press Accept.

![The macro panel: Load file and Accept buttons, hour and minute boxes, optional time window and a status box](version-2018-excel-filter/panel-2018-recreation.png)

**Today: normalised indicators** ([`output-today-ro-indicators.xlsx`](version-today-analyzer/output-today-ro-indicators.xlsx)): measured and normalised permeate flow and salt passage per window.

![Measured and normalised permeate flow and salt passage over the 88 valid windows; the normalised lines are much flatter](version-today-analyzer/output-today-ro-indicators.png)

## How it works

```mermaid
flowchart LR
    A[Raw export<br/>public NREL RO data, 0.25 s] --> B[Reader<br/>finds the header, joins date and time]
    B --> C[Exact-mode filter<br/>Python select_exact]
    B --> D[Excel panel<br/>VBA, same rules]
    C --> E[2018 output<br/>one row per mark, per interval]
    D --> E
    A --> G[Today<br/>window summary, quality flags,<br/>normalised flow and salt passage]
    H[ESWRT plant log<br/>18 real cleanings] --> I[Cleaning rule<br/>how often it was right]
```

Invalid values are reported, never replaced. A test oracle, written from the temporal contract, checks the exact filter against hand-written edge cases and against the first two hours of the NREL export.

| Evidence | Label |
|---|---|
| The 2018 filter, its users and its result | historical: my own work in 2018 |
| Exact-mode filter in Python and the macro workbook | reconstruction |
| Window summary, normalised indicators, cleaning-rule test | prototype on public data |
| Test oracle | hand-written cases from the temporal contract, cross-checked on NREL data |

## Documentation

- 2018 and today, with the figures and their sources: [EN](docs/case-2018-then-and-now.md), [ES](docs/case-2018-then-and-now.es.md).
- Data files, provenance and licences: [EN](data/README.md), [ES](data/README.es.md); columns: [EN](docs/data-dictionary.md), [ES](docs/data-dictionary.es.md).
- Temporal contract and test oracle: [EN](docs/temporal-contract.md), [ES](docs/temporal-contract.es.md).
- Exact-mode filter `scada_toolkit.filter.select_exact`: [EN](docs/filter.md), [ES](docs/filter.es.md); benchmark: [EN](docs/benchmark.md), [ES](docs/benchmark.es.md).

## Run it

```bash
pip install -r requirements.txt
python -m pytest tests          # from this directory (2 to 3 min: the oracle is slow by design)
python benchmarks/bench_filter.py
PYTHONPATH=src python -m scada_toolkit.filter data/nrel_2h.csv out.csv --interval 10 \
  --start "2026-01-05 08:00:00" --end "2026-01-05 10:00:00" --columns feed_flow_l_min,feed_pressure_bar,permeate_flow_l_min

# 2018 output, today's indicators and the cleaning-rule test on public data
PYTHONPATH=src python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz version-2018-excel-filter/output-2018-exact-marks.xlsx
PYTHONPATH=src python -m scada_toolkit.ro_kpis data/nrel_export.csv.gz version-today-analyzer/output-today-ro-indicators.xlsx
PYTHONPATH=src python -m scada_toolkit.cleaning_rule data/eswrt
PYTHONPATH=src python -m scada_toolkit.views    # the PNG views, in each version folder

# web analyzer: then open http://localhost:8000/version-today-analyzer/
python -m http.server 8000
```

## Excel macro filter

[`version-2018-excel-filter/scada-reconstructed-workbook.xlsm`](version-2018-excel-filter/scada-reconstructed-workbook.xlsm)
recreates the 2018 macro box as a panel: **Load file**, hours and minutes,
**Accept**. It is generated from the VBA modules in [`version-2018-excel-filter/vba/`](version-2018-excel-filter/vba/)
by `scada_toolkit.vba_project` and holds no data. Build and use:
[EN](version-2018-excel-filter/BUILD.md), [ES](version-2018-excel-filter/BUILD.es.md). Docs: [EN](docs/excel-filter.md) ·
[ES](docs/excel-filter.es.md). In desktop Excel, `RunScadaSelfTests` (`Alt+F8`) runs the
self-tests; in CI the modules are checked statically and the workbook is rebuilt byte for byte.

## Data sources

- Sitterley, K., Jenne, S. and Binger, Z. (2025). *Experimental Wave Desalination Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository, submission 649, National Renewable Energy Laboratory. CC BY 4.0. <https://mhkdr.openei.org/submissions/649>
- Su, Y. H. (2026). *Auditable clean-in-place decision support from routine single-plant SWRO SCADA: reproducibility deposit*. Zenodo. <https://doi.org/10.5281/zenodo.21055948>. Data CC BY 4.0, code MIT.
- ASTM D4516, *Standard Practice for Standardizing Reverse Osmosis Performance Data* (method only, no data).

How each file in [`data/`](data/) was derived from these sources: [data/README.md](data/README.md) ([ES](data/README.es.md)). Both output workbooks also name their source on the Parameters sheet.
