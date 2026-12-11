# SCADA Operational Data Processing Toolkit

All data in this project is **synthetic** (no real plant, company or person).

- SCADA-00: synthetic reverse-osmosis plant data. See [docs/data-dictionary.md](docs/data-dictionary.md).
- SCADA-01: temporal contract and test oracle. See [docs/temporal-contract.md](docs/temporal-contract.md).
- SCADA-03: exact-mode temporal filter `scada_toolkit.filter.select_exact`.
  See [docs/filter.md](docs/filter.md) (EN), [docs/filter.es.md](docs/filter.es.md) (ES) and
  [docs/benchmark.md](docs/benchmark.md).

```bash
pip install -r requirements.txt
python -m pytest tests          # from this directory (about 1-2 min: the oracle is slow by design)
python benchmarks/bench_filter.py
PYTHONPATH=src python -m scada_toolkit.filter data/sample_24h.csv out.csv --interval 10 \
  --start "2026-03-14 12:00:00" --end "2026-03-15 12:00:00"
```

## SCADA-02 — Excel macro filter

VBA modules in [`excel/vba/`](excel/vba/) filter a CSV/XLSX to exact 10 / 60 /
N-minute marks into a new sheet. Build steps: [`excel/BUILD.md`](excel/BUILD.md).
Docs: [EN](docs/excel-filter.md) · [ES](docs/excel-filter.es.md). Not yet run
in desktop Excel (blocker recorded in BUILD.md).
