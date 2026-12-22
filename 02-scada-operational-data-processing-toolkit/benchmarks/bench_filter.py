"""Reproducible benchmark of select_exact on the public NREL export (data/nrel_export.csv.gz).

Usage (from this project's directory):  python benchmarks/bench_filter.py
Prints the environment and the median and minimum wall time of 5 runs per step.
Times depend on the machine; the row and mark counts are deterministic.
"""
import gzip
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

RUNS = 5
SOURCE = ROOT / "data" / "nrel_export.csv.gz"
START = datetime(2026, 1, 5, 8)              # first reading of the export
COLS = ["feed_flow_l_min", "feed_pressure_bar", "feed_conductivity_uscm", "feed_temperature_c",
        "permeate_flux_lmh", "permeate_conductivity_uscm", "permeate_flow_l_min",
        "reject_conductivity_uscm", "reject_flow_l_min", "reject_pressure_bar",
        "backpressure_valve_pct", "feed_tds_est_mg_l"]
# Physical validity limits, the same the analyzer applies (version-today-analyzer/motor.js).
RANGES = {c: (0.0, float("inf")) for c in COLS}
RANGES.update(feed_temperature_c=(0.0, 45.0), feed_pressure_bar=(0.0, 85.0),
              reject_pressure_bar=(0.0, 85.0), backpressure_valve_pct=(0.0, 100.0))


def timed(fn):
    ts = []
    for _ in range(RUNS):
        t0 = time.perf_counter()
        out = fn()
        ts.append(time.perf_counter() - t0)
    return out, statistics.median(ts), min(ts)


def main():
    print(f"python {platform.python_version()} | pandas {pd.__version__} | numpy {np.__version__} | "
          f"{platform.platform()} | {platform.machine()}")
    text = gzip.decompress(SOURCE.read_bytes()).decode()
    (df, tcol), med, mn = timed(lambda: read_scada_csv(text))
    print(f"read_scada_csv: rows={len(df)} median={med:.3f}s min={mn:.3f}s")
    last = pd.to_datetime(df[tcol]).max().ceil("h").to_pydatetime()
    for interval in (10, 60):
        (sel, rep), med, mn = timed(lambda interval=interval: select_exact(
            df, tcol, interval, START, last, value_columns=COLS, ranges=RANGES))
        print(f"select_exact {interval:>2} min: window={START:%Y-%m-%d %H:%M}->{last:%Y-%m-%d %H:%M} "
              f"marks={rep['expected']} ok={rep['ok']} missing={rep['missing']} "
              f"invalid_value={rep['invalid_value']} conflict={rep['conflict']} "
              f"median={med:.3f}s min={mn:.3f}s")


if __name__ == "__main__":
    main()
