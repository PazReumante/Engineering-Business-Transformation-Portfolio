# SCADA-03 — Reproducible benchmark

[Español](benchmark.es.md)

Script: [`benchmarks/bench_filter.py`](../benchmarks/bench_filter.py). Input: `data/nrel_export.csv.gz`, the public NREL export (240,041 readings every 0.25 s, 12 measured variables, window 2026-01-05 08:00 → 2026-01-06 04:00). Each step is run 5 times; the table gives the median and the fastest run.

```bash
pip install -r requirements.txt
python benchmarks/bench_filter.py   # from 02-scada-operational-data-processing-toolkit/
```

Environment of the recorded run: 4 vCPU Intel Xeon at 2.10 GHz, Linux x86_64, Python 3.13.18, pandas 3.1.2, numpy 2.5.5.

| Step | Marks | ok | missing | Median | Fastest |
|---|---|---|---|---|---|
| `read_scada_csv` (240,041 rows) | not applicable | not applicable | not applicable | 1.902 s | 1.684 s |
| `select_exact`, 10 min | 120 | 119 | 1 | 0.550 s | 0.387 s |
| `select_exact`, 60 min | 20 | 20 | 0 | 0.360 s | 0.353 s |

The counts are the same on every machine; the times are those of the environment above. The missing 10-minute mark falls in one of the gaps between NREL runs, where the source has no reading. No value is outside the physical validity limits, which are the same the analyzer applies.

The same filter is checked against the stdlib oracle on the first two hours of the export in `tests/test_filter.py` (`test_nrel_2h_matches_oracle`).
