# SCADA Operational Data Processing Toolkit

In 2018 I built an Excel macro that filtered raw SCADA exports of a reverse-osmosis plant to fixed time marks, so process engineers could review membrane condition in 10 to 15 minutes instead of about a week. This project recreates that filter in Python and VBA, runs it on public seawater RO data, and shows what I would add today: window summaries, data-quality flags, normalised indicators and a cleaning rule measured against real cleanings.

**Project ID:** SCADA  
**Individual contribution:** historical (declared): I designed and built the original 2018 filter and its executive dashboard; the original files were not kept. Everything in this folder is new code.  
**Nature of the work:** reconstruction and prototype, on public data (NREL, ESWRT) and on synthetic test data. Sources and licences: [data/README.md](data/README.md).  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [2018 and today](docs/case-2018-then-and-now.md) ([ES](docs/case-2018-then-and-now.es.md)) · [Exact-mode filter](docs/filter.md) ([ES](docs/filter.es.md)) · [Macro workbook](excel/BUILD.md) · [Benchmark](docs/benchmark.md)

## How it works

```mermaid
flowchart LR
    A[Raw export<br/>public NREL RO data, 0.25 s<br/>or synthetic test data, 1 s] --> B[Reader<br/>finds the header, joins date and time]
    B --> C[Exact-mode filter<br/>Python select_exact]
    B --> D[Excel panel<br/>VBA, same rules]
    C --> E[2018 output<br/>one row per mark, per interval]
    D --> E
    A --> G[Today<br/>window summary, quality flags,<br/>normalised flow and salt passage]
    H[ESWRT plant log<br/>18 real cleanings] --> I[Cleaning rule<br/>how often it was right]
```

Invalid values are reported, never replaced. A test oracle checks the exact filter against a list of injected edge cases in the synthetic data.

| Evidence | Label |
|---|---|
| The 2018 filter, its users and its result | historical (declared) |
| Exact-mode filter in Python and the macro workbook | reconstruction |
| Window summary, normalised indicators, cleaning-rule test | prototype on public data |
| `sample_24h.csv` and the test oracle | simulation (synthetic) |

## Documentation

- 2018 and today, with the figures and their sources: [EN](docs/case-2018-then-and-now.md), [ES](docs/case-2018-then-and-now.es.md).
- Data files, provenance and licences: [data/README.md](data/README.md); columns: [data dictionary](docs/data-dictionary.md).
- Temporal contract and test oracle: [temporal contract](docs/temporal-contract.md).
- Exact-mode filter `scada_toolkit.filter.select_exact`: [EN](docs/filter.md), [ES](docs/filter.es.md) and [benchmark](docs/benchmark.md).

## Run it

```bash
pip install -r requirements.txt
python -m pytest tests          # from this directory (about 1-2 min: the oracle is slow by design)
python benchmarks/bench_filter.py
PYTHONPATH=src python -m scada_toolkit.filter data/sample_24h.csv out.csv --interval 10 \
  --start "2026-03-14 12:00:00" --end "2026-03-15 12:00:00"

# 2018 output, today's indicators and the cleaning-rule test on public data
PYTHONPATH=src python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz exact-marks.xlsx
PYTHONPATH=src python -m scada_toolkit.ro_kpis data/nrel_export.csv.gz ro-indicators.xlsx
PYTHONPATH=src python -m scada_toolkit.cleaning_rule data/eswrt
```

## Excel macro filter

[`excel/scada-reconstructed-workbook.xlsm`](excel/scada-reconstructed-workbook.xlsm)
recreates the 2018 macro box as a panel: **Load file**, hours and minutes,
**Accept**. It is generated from the VBA modules in [`excel/vba/`](excel/vba/)
by `scada_toolkit.vba_project` and holds no data. Build and use:
[`excel/BUILD.md`](excel/BUILD.md). Docs: [EN](docs/excel-filter.md) ·
[ES](docs/excel-filter.es.md). The self-test has not yet been run in desktop
Excel.
