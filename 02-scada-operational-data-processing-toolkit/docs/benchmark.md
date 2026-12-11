# SCADA-03 — Reproducible benchmark

Script: [`benchmarks/bench_filter.py`](../benchmarks/bench_filter.py). Input: `data/sample_24h.csv`
(86 400 synthetic 1 Hz rows, window 2026-03-14 12:00 → 2026-03-15 12:00). Median of 5 runs.

```bash
pip install -r requirements.txt
python benchmarks/bench_filter.py   # from 02-scada-operational-data-processing-toolkit/
```

Environment of the recorded run: Apple M5 (arm64), macOS 27.2.1, Python 3.9.6, pandas 2.3.3, numpy 2.0.2.

| Step | Marks | ok | Median | Min |
|---|---|---|---|---|
| `read_scada_csv` (86 400 rows) | — | — | 0.729 s | 0.438 s |
| `select_exact`, 10 min | 144 | 144 | 0.056 s | 0.054 s |
| `select_exact`, 60 min | 24 | 24 | 0.034 s | 0.034 s |

Row counts are deterministic; times depend on the machine and are indicative only (one machine, one run
of the script, no CPU pinning). Validated against the stdlib oracle in `tests/test_filter.py`
(`test_sample_24h_matches_oracle`).
