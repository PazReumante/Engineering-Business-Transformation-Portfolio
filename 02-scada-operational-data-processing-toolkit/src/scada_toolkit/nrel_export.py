"""SCADA-04: turn the public NREL wave-desalination runs into one SCADA-style export.

Source: Sitterley, K., Jenne, S. and Binger, Z. (2025). *Experimental Wave Desalination
Data with Variable Feed and Pressure Input*. Marine and Hydrokinetic Data Repository
(MHKDR), submission 649, National Renewable Energy Laboratory. Licence CC BY 4.0.
https://mhkdr.openei.org/submissions/649

Transformations (each one documented; no measurement is invented):

- Runs come as separate files with a relative index, one row every 0.25 s. They are laid
  end to end on one timeline that starts at :data:`START` (an arbitrary date: the source has
  none). Each run starts at the next 10-minute mark after the previous one ends, so the
  timeline has gaps without data between runs.
- Units: psi to bar, mS/cm to uS/cm.
- Estimated feed TDS uses the source README relation C [g/L] = K [mS/cm] x 0.6638.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

START = pd.Timestamp("2026-01-05 08:00:00")
PSI_TO_BAR = 0.0689476
SAMPLE_S = 0.25
RUN_GROUPS = ("steady_state", "ramp", "sine", "wec_sim")
G_L_PER_MS_CM = 0.6638
COLUMNS = {
    "Feed Flowrate (L/min)": "feed_flow_l_min",
    "Feed Pressure (psi)": "feed_pressure_bar",
    "Feed Conductivity (mS/cm)": "feed_conductivity_uscm",
    "Feed Temperature (C)": "feed_temperature_c",
    "Water Flux (LMH)": "permeate_flux_lmh",
    "Permeate 1 Conductivity (uS/cm)": "permeate_conductivity_uscm",
    "Permeate 1 Flowrate (L/min)": "permeate_flow_l_min",
    "Reject Conductivity (mS/cm)": "reject_conductivity_uscm",
    "Reject Flowrate (L/min)": "reject_flow_l_min",
    "Reject Pressure (psi)": "reject_pressure_bar",
    "Backpressure Valve Open (%)": "backpressure_valve_pct",
}


def _run(path: Path, t0: pd.Timestamp) -> pd.DataFrame:
    raw = pd.read_csv(path)
    out = pd.DataFrame({"timestamp": t0 + pd.to_timedelta(raw["Index"] * SAMPLE_S, unit="s")})
    for src, dst in COLUMNS.items():
        v = raw[src].astype(float)
        if "(psi)" in src:
            v = v * PSI_TO_BAR
        if "(mS/cm)" in src:
            v = v * 1000
        out[dst] = v.round(3)
    out["feed_tds_est_mg_l"] = (raw["Feed Conductivity (mS/cm)"] * G_L_PER_MS_CM * 1000).round(0)
    out["run"] = path.stem
    return out


def build_export(folder: str | Path, start: pd.Timestamp = START) -> pd.DataFrame:
    """Read every run under ``folder/<group>/*.csv`` and return one export on a single timeline."""
    parts, t0 = [], start
    for group in RUN_GROUPS:
        for f in sorted(Path(folder, group).glob("*.csv")):
            part = _run(f, t0)
            parts.append(part)
            t0 = (part["timestamp"].iloc[-1] + pd.Timedelta(seconds=1)).ceil("10min")
    if not parts:
        raise FileNotFoundError(f"no run files under {folder} ({', '.join(RUN_GROUPS)})")
    return pd.concat(parts, ignore_index=True)


def write_export(df: pd.DataFrame, path: str | Path) -> None:
    """Write with millisecond timestamps (``.csv`` or ``.csv.gz``)."""
    out = df.copy()
    out["timestamp"] = out["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S.%f").str[:-3]
    out.to_csv(path, index=False, lineterminator="\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build a SCADA-style export from the NREL runs.")
    ap.add_argument("folder", help="folder with steady_state/, ramp/, sine/ and wec_sim/")
    ap.add_argument("out", help="output .csv or .csv.gz")
    ap.add_argument("--hours", type=float, help="keep only the first N hours of the timeline")
    args = ap.parse_args(argv)
    df = build_export(args.folder)
    if args.hours:
        df = df[df["timestamp"] < df["timestamp"].iloc[0] + pd.Timedelta(hours=args.hours)]
    write_export(df, args.out)
    print(f"{len(df)} rows, {df['run'].nunique()} runs, {df['timestamp'].iloc[0]} to {df['timestamp'].iloc[-1]}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
