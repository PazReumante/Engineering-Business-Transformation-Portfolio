"""SCADA-04: the improved filter. Summarises every window and normalises RO performance.

Differences with the exact-mark filter of 2018 (:mod:`scada_toolkit.filter`):

1. Instead of keeping the one reading that falls on the mark, it summarises the whole
   window: mean, minimum, maximum, number of readings and coverage.
2. It flags data-quality problems instead of hiding them: low coverage, values outside
   plausible ranges, and reject pressure above feed pressure.
3. It computes normalised indicators in the style of ASTM D4516: normalised permeate flow
   and normalised salt passage (from salt permeability computed reading by reading), both
   relative to the median of the first valid windows, with configurable alerts.

The osmotic pressure and temperature correction are engineering approximations for NaCl
water (see the constants below); they are meant to show trends, not to certify membranes.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd

HZ = 4                    # readings per second in the NREL source (0.25 s)
R = 0.08314               # L·bar/(mol·K)
NACL_G_MOL = 58.44
G_L_PER_MS_CM = 0.6638    # NREL README relation for NaCl water
MIN_COVERAGE = 80.0       # % of the expected readings in a window
MIN_NDP = 10.0            # bar; below it the estimated osmotic pressure error dominates
N_BASE = 3                # valid windows whose median is the baseline
THRESHOLDS = {"normalised_flow_drop_pct": -10.0, "salt_passage_rise_pct": 10.0}
RANGES = {"feed_temperature_c": (5, 40), "feed_pressure_bar": (0, 83),
          "feed_flow_l_min": (0, 40), "permeate_flow_l_min": (0, 10)}
KEY = ["feed_flow_l_min", "feed_pressure_bar", "reject_pressure_bar", "feed_temperature_c",
       "feed_conductivity_uscm", "permeate_conductivity_uscm", "reject_conductivity_uscm",
       "permeate_flow_l_min", "reject_flow_l_min"]


def tcf(t):
    """Temperature correction factor, reference 25 °C (the form published by DuPont FilmTec)."""
    t = np.asarray(t, dtype=float)
    k = np.where(t >= 25, 2640, 3020)
    return np.exp(k * (1 / 298 - 1 / (273 + t)))


def osmotic_pressure_bar(us_cm, t):
    """Osmotic pressure (bar) of NaCl water from conductivity, van 't Hoff."""
    c = np.asarray(us_cm, dtype=float) / 1000 * G_L_PER_MS_CM  # g/L
    return 2 * c / NACL_G_MOL * R * (273.15 + np.asarray(t, dtype=float))


def windows(df: pd.DataFrame, minutes: int) -> pd.DataFrame:
    """One row per window: readings, coverage, mean/min/max of each key variable and quality counts."""
    df = df.copy()
    df["window"] = df["timestamp"].dt.floor(f"{minutes}min")
    g = df.groupby("window")
    out = pd.DataFrame({"readings": g.size()})
    out["coverage_pct"] = (out["readings"] / (minutes * 60 * HZ) * 100).clip(upper=100).round(1)
    out["runs"] = g["run"].agg(lambda s: ";".join(dict.fromkeys(s)))
    for c in KEY:
        out[c + "_mean"] = g[c].mean()
        out[c + "_min"] = g[c].min()
        out[c + "_max"] = g[c].max()
    for c, (lo, hi) in RANGES.items():
        out["out_of_range_" + c] = g[c].agg(lambda s, lo=lo, hi=hi: int(((s < lo) | (s > hi)).sum()))
    # Salt permeability per reading, B = Qp*Cp/(Cfc-Cp)/TCF, then averaged: averaging first
    # would bias the result whenever pressure swings inside the window.
    cfc = (df["feed_conductivity_uscm"] + df["reject_conductivity_uscm"]) / 2
    cp = df["permeate_conductivity_uscm"]
    b = df["permeate_flow_l_min"] * cp / (cfc - cp) / tcf(df["feed_temperature_c"])
    out["salt_permeability_mean"] = b.groupby(df["window"]).mean()
    fp = g["feed_pressure_bar"]
    out["feed_pressure_cv_pct"] = (fp.std() / fp.mean() * 100).round(1)
    dp = df["feed_pressure_bar"] - df["reject_pressure_bar"]
    out["negative_dp_pct"] = (dp.lt(0).groupby(df["window"]).mean() * 100).round(1)
    return out


def indicators(v: pd.DataFrame) -> pd.DataFrame:
    """Normalised flow and salt passage per window, their change against the baseline, and alerts."""
    def m(c):
        return v[c + "_mean"]

    t = m("feed_temperature_c")
    cfc = (m("feed_conductivity_uscm") + m("reject_conductivity_uscm")) / 2
    dp = m("feed_pressure_bar") - m("reject_pressure_bar")
    ndp = (m("feed_pressure_bar") - dp.clip(lower=0) / 2
           - (osmotic_pressure_bar(cfc, t) - osmotic_pressure_bar(m("permeate_conductivity_uscm"), t)))
    ind = pd.DataFrame(index=v.index)
    ind["tcf"] = tcf(t)
    ind["ndp_bar"] = ndp
    ind["permeate_flow_l_min"] = m("permeate_flow_l_min")
    ok = (v["coverage_pct"] >= MIN_COVERAGE) & (ndp >= MIN_NDP)
    if not ok.any():
        raise ValueError("no window meets the coverage and NDP minimums: no baseline")
    base = ind[ok].iloc[:N_BASE].median()
    # Normalised flow (ASTM D4516): Qp x (NDP_base / NDP) x (TCF_base / TCF)
    ind["normalised_permeate_flow_l_min"] = (ind["permeate_flow_l_min"] * (base["ndp_bar"] / ndp)
                                             * (base["tcf"] / ind["tcf"]))
    ind["salt_passage_pct"] = m("permeate_conductivity_uscm") / cfc * 100
    # Salt flux barely depends on water flux, so the temperature-corrected salt permeability B
    # holds while the membrane does not change. Expressed as the salt passage the membrane would
    # show under baseline conditions.
    b_base = v["salt_permeability_mean"][ok].iloc[:N_BASE].median()
    sp_base = ind["salt_passage_pct"][ok].iloc[:N_BASE].median()
    ind["normalised_salt_passage_pct"] = sp_base * v["salt_permeability_mean"] / b_base
    ind["feed_pressure_cv_pct"] = v["feed_pressure_cv_pct"]
    q_base = ind["normalised_permeate_flow_l_min"][ok].iloc[:N_BASE].median()
    s_base = ind["normalised_salt_passage_pct"][ok].iloc[:N_BASE].median()
    ind["normalised_flow_change_pct"] = (ind["normalised_permeate_flow_l_min"] / q_base - 1) * 100
    ind["salt_passage_change_pct"] = (ind["normalised_salt_passage_pct"] / s_base - 1) * 100
    ind["channel_dp_bar"] = dp
    ind["quality"] = np.where(v["coverage_pct"] < MIN_COVERAGE, "excluded: low coverage",
                              np.where(ndp < MIN_NDP, "excluded: low NDP", "ok"))
    ind["dp_note"] = np.where(v["negative_dp_pct"] > 50,
                              "reject pressure above feed pressure: DP not computable", "")
    alerts = []
    for _, r in ind.iterrows():
        a = []
        if r["quality"] == "ok":
            if r["normalised_flow_change_pct"] <= THRESHOLDS["normalised_flow_drop_pct"]:
                a.append("normalised flow low")
            if r["salt_passage_change_pct"] >= THRESHOLDS["salt_passage_rise_pct"]:
                a.append("salt passage high")
        alerts.append("; ".join(a))
    ind["alert"] = alerts
    return ind


def _cell(x):
    if isinstance(x, pd.Timestamp):
        return x.to_pydatetime()
    if isinstance(x, (float, np.floating)):
        return None if math.isnan(x) else round(float(x), 4)
    return x.item() if isinstance(x, np.generic) else x


def write_workbook(path, v: pd.DataFrame, ind: pd.DataFrame, minutes: int, report: dict) -> None:
    """Parameters, Windows, Indicators and a chart of measured vs normalised permeate flow."""
    from openpyxl import Workbook
    from openpyxl.chart import LineChart, Reference
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Parameters"
    rows = [("Window (min)", minutes), ("Minimum coverage (%)", MIN_COVERAGE),
            ("Minimum NDP (bar)", MIN_NDP), *[(f"Threshold {k}", val) for k, val in THRESHOLDS.items()],
            ("Data", "NREL, Experimental Wave Desalination Data (2025), CC BY 4.0, "
                     "mhkdr.openei.org/submissions/649"),
            ("Note", "Timeline assembled: the source only has relative time per run"),
            *report.items()]
    for r in rows:
        ws.append(list(r))
    ws.column_dimensions["A"].width = 40
    ind = ind.assign(alert=ind["alert"].replace("", "none"),
                     dp_note=ind["dp_note"].replace("", "DP computable"))
    for name, d in (("Windows", v), ("Indicators", ind)):
        w = wb.create_sheet(name)
        d = d.reset_index()
        w.append([str(c) for c in d.columns])
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E79")
        for row in d.itertuples(index=False):
            w.append([_cell(x) for x in row])
        w.freeze_panes = "B2"
        for i in range(1, len(d.columns) + 1):
            w.column_dimensions[get_column_letter(i)].width = 16
        w.column_dimensions["A"].width = 20
    w = wb["Indicators"]
    ch = LineChart()
    ch.title = "Permeate flow: measured vs normalised"
    ch.y_axis.title = "L/min"
    ch.height, ch.width = 9, 22
    cols = [c.value for c in w[1]]
    for name in ("permeate_flow_l_min", "normalised_permeate_flow_l_min"):
        j = cols.index(name) + 1
        ch.add_data(Reference(w, min_col=j, min_row=1, max_row=w.max_row), titles_from_data=True)
    cs = wb.create_sheet("Chart")
    cs["A1"] = "Permeate flow: measured vs normalised, per window (data: sheet Indicators)"
    cs["A1"].font = Font(bold=True)
    cs.add_chart(ch, "A3")
    wb.save(path)


def read_export(path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def run(src, out=None, minutes: int = 10):
    """Windows and indicators for an export; writes the workbook when ``out`` is given."""
    df = read_export(src)
    v = windows(df, minutes)
    ind = indicators(v)
    report = {"Readings": len(df), "Windows": len(v),
              "Windows excluded for quality": int((ind["quality"] != "ok").sum()),
              "Windows with an alert": int((ind["alert"] != "").sum())}
    if out is not None:
        write_workbook(Path(out), v, ind, minutes, report)
    return v, ind, report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Window summary and normalised RO indicators.")
    ap.add_argument("export", help="export .csv or .csv.gz (see scada_toolkit.nrel_export)")
    ap.add_argument("out", help="output .xlsx")
    ap.add_argument("--minutes", type=int, default=10)
    args = ap.parse_args(argv)
    _, _, report = run(args.export, args.out, args.minutes)
    print(report)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
