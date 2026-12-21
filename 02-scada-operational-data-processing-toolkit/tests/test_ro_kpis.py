"""SCADA-04: window summary and normalised RO indicators (the improved filter)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit import ro_kpis as K  # noqa: E402

T0 = pd.Timestamp("2026-01-05 08:00")
N_WIN = 10 * 60 * K.HZ


def _export(n_windows=5, flow=(1.0,) * 5, perm_cond=(500.0,) * 5, short=()):
    parts = []
    for w in range(n_windows):
        n = N_WIN // 4 if w in short else N_WIN
        ts = T0 + pd.Timedelta(minutes=10 * w) + pd.to_timedelta(np.arange(n) / K.HZ, unit="s")
        parts.append(pd.DataFrame({
            "timestamp": ts, "feed_flow_l_min": 10.0, "feed_pressure_bar": 50.0,
            "reject_pressure_bar": 49.0, "feed_temperature_c": 20.0,
            "feed_conductivity_uscm": 50000.0, "reject_conductivity_uscm": 52000.0,
            "permeate_conductivity_uscm": perm_cond[w], "permeate_flow_l_min": flow[w],
            "reject_flow_l_min": 9.0, "run": f"run{w // 2}"}))
    return pd.concat(parts, ignore_index=True)


def test_tcf_reference_and_direction():
    assert K.tcf(25) == pytest.approx(1.0)
    assert K.tcf(15) < 1 < K.tcf(35)


def test_osmotic_pressure_of_seawater():
    # 35 g/L NaCl at 25 °C is about 29 bar by van 't Hoff
    assert K.osmotic_pressure_bar(35 / K.G_L_PER_MS_CM * 1000, 25) == pytest.approx(29.7, abs=0.5)


def test_windows_summary():
    df = _export(short=(2,))
    df.loc[5, "feed_temperature_c"] = 80.0
    v = K.windows(df, 10)
    assert list(v["readings"]) == [N_WIN, N_WIN, N_WIN // 4, N_WIN, N_WIN]
    assert v["coverage_pct"].iloc[2] == 25.0
    assert v["out_of_range_feed_temperature_c"].iloc[0] == 1
    assert v["runs"].iloc[2] == "run1"
    assert v["negative_dp_pct"].iloc[0] == 0


def test_indicators_alerts_and_quality():
    flow = (1.0, 1.0, 1.0, 1.0, 0.8)          # last window: 20 % less flow
    cond = (500.0, 500.0, 500.0, 500.0, 700.0)  # and about 13 % more salt permeability
    ind = K.indicators(K.windows(_export(flow=flow, perm_cond=cond, short=(1,)), 10))
    assert list(ind["quality"]) == ["ok", "excluded: low coverage", "ok", "ok", "ok"]
    assert ind["normalised_flow_change_pct"].iloc[0] == pytest.approx(0, abs=1e-9)
    assert ind["normalised_flow_change_pct"].iloc[4] == pytest.approx(-20, abs=0.5)
    assert ind["alert"].iloc[4] == "normalised flow low; salt passage high"
    assert ind["alert"].iloc[1] == ""


def test_indicators_flags_low_ndp_and_negative_dp():
    df = _export(n_windows=2)
    df["reject_pressure_bar"] = 51.0
    df.loc[df["timestamp"] >= T0 + pd.Timedelta(minutes=10), "feed_pressure_bar"] = 30.0
    ind = K.indicators(K.windows(df, 10))
    assert ind["quality"].iloc[1] == "excluded: low NDP"
    assert ind["dp_note"].iloc[0].startswith("reject pressure above feed pressure")


def test_indicators_without_valid_window():
    with pytest.raises(ValueError):
        K.indicators(K.windows(_export(n_windows=1, short=(0,)), 10))


def test_run_writes_workbook(tmp_path):
    src = tmp_path / "e.csv"
    _export().to_csv(src, index=False)
    v, ind, report = K.run(src, tmp_path / "k.xlsx")
    assert report == {"Readings": 5 * N_WIN, "Windows": 5, "Windows excluded for quality": 0,
                      "Windows with an alert": 0}
    from openpyxl import load_workbook
    wb = load_workbook(tmp_path / "k.xlsx")
    assert wb.sheetnames == ["Parameters", "Windows", "Indicators", "Chart"]
    assert wb["Chart"]._charts


def test_main_on_committed_sample(tmp_path, capsys):
    assert K.main([str(ROOT / "data" / "nrel_2h.csv"), str(tmp_path / "k.xlsx"), "--minutes", "10"]) == 0
    assert "'Windows': 12" in capsys.readouterr().out


def test_workbook_has_no_empty_cells(tmp_path):
    """Windows with no alert, or with a computable DP, say so instead of leaving the cell blank."""
    src = tmp_path / "e.csv"
    _export().to_csv(src, index=False)
    K.run(src, tmp_path / "k.xlsx")
    from openpyxl import load_workbook
    wb = load_workbook(tmp_path / "k.xlsx")
    for name in ("Parameters", "Windows", "Indicators", "Chart"):
        assert all(c.value is not None for row in wb[name].iter_rows() for c in row), name
    head = [c.value for c in wb["Indicators"][1]]
    alerts = {r[head.index("alert")] for r in wb["Indicators"].iter_rows(min_row=2, values_only=True)}
    assert alerts == {"none"}
