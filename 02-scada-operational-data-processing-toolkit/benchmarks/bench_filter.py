"""Reproducible benchmark of select_exact on data/sample_24h.csv (synthetic).

Usage (from this project's directory):  python benchmarks/bench_filter.py
Prints environment and median/min wall time of 5 runs per scenario. Timing is
machine dependent; the row counts are deterministic.
"""
import platform
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit.filter import read_scada_csv, select_exact  # noqa: E402
from scada_toolkit.generator import SPECS  # noqa: E402

RUNS = 5
START = datetime(2026, 3, 14, 12)
cols = list(SPECS)
ranges = {c: (s.lo, s.hi) for c, s in SPECS.items()}


def timed(fn):
    ts = []
    for _ in range(RUNS):
        t0 = time.perf_counter()
        out = fn()
        ts.append(time.perf_counter() - t0)
    return out, statistics.median(ts), min(ts)


print(f"python {platform.python_version()} | pandas {pd.__version__} | numpy {np.__version__} | "
      f"{platform.platform()} | {platform.machine()}")
(df_tcol), t_med, t_min = timed(lambda: read_scada_csv(ROOT / "data" / "sample_24h.csv"))
df, tcol = df_tcol
print(f"read_scada_csv: rows={len(df)} median={t_med:.3f}s min={t_min:.3f}s")
for interval in (10, 60):
    (sel, rep), med, mn = timed(lambda interval=interval: select_exact(
        df, tcol, interval, START, START + pd.Timedelta(hours=24), value_columns=cols, ranges=ranges))
    print(f"select_exact {interval:>2} min: marks={rep['expected']} ok={rep['ok']} "
          f"missing={rep['missing']} invalid_value={rep['invalid_value']} "
          f"conflict={rep['conflict']} median={med:.3f}s min={mn:.3f}s")
