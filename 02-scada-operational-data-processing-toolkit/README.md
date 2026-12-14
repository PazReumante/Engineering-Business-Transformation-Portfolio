# SCADA Operational Data Processing Toolkit

Toolkit that takes one day of plant sensor readings, recorded every second, and keeps only the readings at exact time marks (every 10, 60 or N minutes), reporting every mark it could not fill instead of hiding it. The case is based on the author's own work at a water treatment company, whose name is kept confidential. The plant data is generated with a fixed seed and includes the faults typical of a real operation (missing, duplicate and out-of-range readings), so every result can be recomputed. It contains no client records.

**Project ID:** SCADA  
**Individual contribution:** the author's own work at a water treatment company (name kept confidential).  
**Nature of the work:** reconstruction of that work, with plant data generated for this portfolio.  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Main evidence:** [Exact-mode filter](docs/filter.md) ([ES](docs/filter.es.md)) · [Benchmark](docs/benchmark.md) · [Temporal contract](docs/temporal-contract.md)

## How it works

```mermaid
flowchart LR
    A[Synthetic plant data<br/>1 reading per second, 86,400 rows<br/>with injected gaps and duplicates] --> B[Reader<br/>finds the header, joins date and time]
    B --> C[Exact-mode filter<br/>Python select_exact]
    B --> D[Excel macro<br/>VBA, same rules]
    C --> E[One row per mark<br/>ok, missing, conflict or invalid value]
    D --> E
    E --> F[Report<br/>expected = ok + missing + conflict + invalid]
```

Invalid values are reported, never replaced. A test oracle checks the filter against the list of injected edge cases.

## Documentation

- Synthetic reverse-osmosis plant data: [data dictionary](docs/data-dictionary.md).
- Temporal contract and test oracle: [temporal contract](docs/temporal-contract.md).
- Exact-mode filter `scada_toolkit.filter.select_exact`: [EN](docs/filter.md), [ES](docs/filter.es.md) and [benchmark](docs/benchmark.md).

## Run it

```bash
pip install -r requirements.txt
python -m pytest tests          # from this directory (about 1-2 min: the oracle is slow by design)
python benchmarks/bench_filter.py
PYTHONPATH=src python -m scada_toolkit.filter data/sample_24h.csv out.csv --interval 10 \
  --start "2026-03-14 12:00:00" --end "2026-03-15 12:00:00"
```

## Excel macro filter

VBA modules in [`excel/vba/`](excel/vba/) filter a CSV/XLSX to exact 10 / 60 /
N-minute marks into a new sheet. Build steps: [`excel/BUILD.md`](excel/BUILD.md).
Docs: [EN](docs/excel-filter.md) · [ES](docs/excel-filter.es.md). Not yet run
in desktop Excel (blocker recorded in BUILD.md).
