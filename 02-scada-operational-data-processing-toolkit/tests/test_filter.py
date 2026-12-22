"""SCADA-03 -- the production filter must reproduce the SCADA-01 oracle.

Every fixture goes through ``test_oracles.oracle_filter`` (stdlib reference) and
``scada_toolkit.filter.select_exact``; statuses, values and counters must match.
"""
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_oracles as O  # noqa: E402
from scada_toolkit.filter import (  # noqa: E402
    AmbiguousTimestampError, HeaderNotFoundError, export_csv, main, read_scada_csv, select_exact)

D0, DAY_S, SHIFT_S = O.D0, O.DAY_S, O.SHIFT_S
COUNT_KEYS = ["expected", "ok", "missing", "conflict", "invalid_value",
              "duplicates_collapsed", "invalid_timestamp", "out_of_window"]


def both(text, start, duration, step, cols, ranges=None, timestamp=None):
    t = O.read_table(text, timestamp)
    want = O.oracle_filter(t, start, duration, step, cols, ranges)
    df, tcol = read_scada_csv(text, timestamp)
    got, rep = select_exact(df, tcol, step // 60, start, start + timedelta(seconds=duration),
                            value_columns=cols, ranges=ranges)
    assert {k: rep[k] for k in COUNT_KEYS} == want.counts
    assert list(got["mark"]) == [r.mark for r in want.marks]
    assert list(got["status"]) == [r.status for r in want.marks]
    for r, (_, g) in zip(want.marks, got.iterrows()):
        assert g["invalid_columns"] == ";".join(r.invalid_columns)
        for c in cols:
            if r.status in ("ok", "invalid_value") and O._value(r.values[c]) is not None:
                assert g[c] == float(r.values[c])
            else:
                assert pd.isna(g[c])
    assert rep["expected"] == rep["ok"] + rep["missing"] + rep["conflict"] + rep["invalid_value"]
    return got, rep, want


@pytest.mark.parametrize("duration, step, n", [
    (DAY_S, 600, 144), (DAY_S, 3600, 24), (SHIFT_S, 600, 72), (SHIFT_S, 3600, 12)])
def test_full_1hz_day(duration, step, n):
    got, rep, _ = both(O.csv_text(["timestamp", "v"], O.series(D0, DAY_S)), D0, duration, step, ["v"])
    assert rep["ok"] == n and rep["missing"] == 0
    assert list(got["v"]) == [k * step for k in range(n)]


def test_never_nearest():
    rows = [["2026-03-14 00:00:00", "1"], ["2026-03-14 00:09:59", "2"],
            ["2026-03-14 00:10:01", "3"], ["2026-03-14 00:20:00", "4"]]
    got, rep, _ = both(O.csv_text(["timestamp", "v"], rows), D0, 1800, 600, ["v"])
    assert list(got["status"]) == ["ok", "missing", "ok"] and rep["missing"] == 1


def test_fractional_seconds():
    rows = [["2026-03-14 00:00:00.000", "1"], ["2026-03-14 00:10:00.400", "2"]]
    both(O.csv_text(["timestamp", "v"], rows), D0, 1200, 600, ["v"])


def test_empty_series():
    _, rep, _ = both(O.csv_text(["timestamp", "v"], []), D0, DAY_S, 600, ["v"])
    assert rep["missing"] == 144


def test_midnight_and_2400():
    t = O.csv_text(["timestamp", "v"], O.series(datetime(2026, 3, 14, 23, 50), 1201))
    both(t, D0, DAY_S, 600, ["v"])
    _, rep, _ = both(t, D0 + timedelta(days=1), DAY_S, 600, ["v"])
    assert rep["ok"] == 2
    rows = [["2026-03-14 23:50:00", "1"], ["2026-03-14 24:00:00", "2"]]
    _, rep, _ = both(O.csv_text(["timestamp", "v"], rows), D0 + timedelta(days=1), DAY_S, 600, ["v"])
    assert rep["invalid_timestamp"] == 1


def test_shift_crossing_midnight():
    t = O.csv_text(["timestamp", "v"], O.series(datetime(2026, 3, 14, 19), 16 * 3600, 1))
    _, rep, _ = both(t, D0 + timedelta(hours=20), SHIFT_S, 600, ["v"])
    assert rep["expected"] == 72 and rep["ok"] == 72


def test_shifted_header_and_not_found():
    pre = ["Export,RO plant", "Generated,2026-03-15", ""]
    both(O.csv_text(["Timestamp", "v"], O.series(D0, 3, 600), preamble=pre), D0, 1800, 600, ["v"])
    with pytest.raises(HeaderNotFoundError):
        read_scada_csv(O.csv_text(["timestamp", "v"], [], preamble=[f"m,{i}" for i in range(50)]))


@pytest.mark.parametrize("dfmt", ["%Y-%m-%d", "%d/%m/%Y"])
def test_separate_date_time(dfmt):
    base = O.series(datetime(2026, 3, 14, 23, 0), 7200, 1)
    rows = []
    for ts, v in base:
        d = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        rows.append([d.strftime(dfmt), d.strftime("%H:%M:%S"), v])
    text = O.csv_text(["Date", "Time", "v"], rows)
    for day in (D0, D0 + timedelta(days=1)):
        both(text, day, DAY_S, 600, ["v"])


def test_spanish_pair_month_first_not_guessed():
    rows = [["14/03/2026", "00:00:00", "1"], ["03/14/2026", "00:10:00", "2"]]
    _, rep, _ = both(O.csv_text(["fecha", "hora", "v"], rows), D0, 1200, 600, ["v"])
    assert rep["invalid_timestamp"] == 1


def test_ambiguous_and_explicit_source():
    rows = []
    for k in range(3):
        t = D0 + timedelta(minutes=10 * k)
        rows.append([t.strftime("%Y-%m-%d %H:%M:%S"),
                     (t + timedelta(seconds=5)).strftime("%Y-%m-%d %H:%M:%S"), str(k)])
    text = O.csv_text(["timestamp", "datetime", "v"], rows)
    with pytest.raises(AmbiguousTimestampError):
        read_scada_csv(text)
    assert both(text, D0, 1800, 600, ["v"], timestamp="timestamp")[1]["ok"] == 3
    assert both(text, D0, 1800, 600, ["v"], timestamp="datetime")[1]["missing"] == 3
    with pytest.raises(AmbiguousTimestampError):
        read_scada_csv(O.csv_text(["timestamp", "date", "time", "v"], []))
    with pytest.raises(ValueError):
        read_scada_csv(O.csv_text(["timestamp", "v"], []), "datetime")


def test_duplicates():
    rows = [["2026-03-14 00:00:00", "5.0"], ["2026-03-14 00:00:00", "5"], ["2026-03-14 00:10:00", "6"]]
    _, rep, _ = both(O.csv_text(["timestamp", "v"], rows), D0, 1200, 600, ["v"])
    assert rep["duplicates_collapsed"] == 1
    rows = [["2026-03-14 00:00:00", "5"], ["2026-03-14 00:00:00", "7"]]
    got, rep, _ = both(O.csv_text(["timestamp", "v"], rows), D0, 600, 600, ["v"])
    assert rep["conflict"] == 1 and pd.isna(got.loc[0, "v"])
    rows = [["2026-03-14 00:00:01", "5"], ["2026-03-14 00:00:01", "7"]]
    _, rep, _ = both(O.csv_text(["timestamp", "v"], rows), D0, 600, 600, ["v"])
    assert rep["conflict"] == 0 and rep["missing"] == 1


def test_invalid_timestamps():
    rows = [["2026-03-14 00:00:00", "1"], ["not a date", "2"], ["", "3"],
            ["2026-02-30 00:10:00", "4"], ["2026-03-14 00:10", "5"]]
    _, rep, _ = both(O.csv_text(["timestamp", "v"], rows), D0, 1200, 600, ["v"])
    assert rep["invalid_timestamp"] == 4


def test_invalid_values_flagged_not_replaced():
    rows = [["2026-03-14 00:00:00", "", "1"], ["2026-03-14 00:10:00", "nan", "1"],
            ["2026-03-14 00:20:00", "-9999", "1"], ["2026-03-14 00:30:00", "1000", "1"],
            ["2026-03-14 00:40:00", "abc", "1"], ["2026-03-14 00:50:00", "120", "999"]]
    text = O.csv_text(["timestamp", "feed_flow_m3h", "feed_ph"], rows)
    got, rep, _ = both(text, D0, 3600, 600, ["feed_flow_m3h", "feed_ph"],
                       {"feed_flow_m3h": (0, 200), "feed_ph": (5.5, 9)})
    assert rep["invalid_value"] == 6 and got.loc[3, "feed_flow_m3h"] == 1000.0
    assert got.loc[5, "invalid_columns"] == "feed_ph"


@pytest.mark.parametrize("seed", range(5))
def test_random_parity(seed):
    rng = random.Random(seed)
    rows = O.series(D0 - timedelta(hours=1), DAY_S + 7200, 1)
    rows = [r for r in rows if rng.random() > 0.002]
    for _ in range(20):
        rows.insert(rng.randrange(len(rows)), list(rows[rng.randrange(len(rows))]))
    for _ in range(10):
        rows[rng.randrange(len(rows))][0] = "garbage"
    for _ in range(10):
        rows[rng.randrange(len(rows))][1] = rng.choice(["", "-9999", "nan"])
    text = O.csv_text(["timestamp", "v"], rows)
    for step in (600, 3600):
        both(text, D0, DAY_S, step, ["v"])


NREL_NUMERIC = ["feed_flow_l_min", "feed_pressure_bar", "feed_conductivity_uscm", "feed_temperature_c",
                "permeate_flux_lmh", "permeate_conductivity_uscm", "permeate_flow_l_min",
                "reject_conductivity_uscm", "reject_flow_l_min", "reject_pressure_bar",
                "backpressure_valve_pct", "feed_tds_est_mg_l"]
# Physical validity limits, the same the analyzer applies (version-today-analyzer/motor.js).
NREL_RANGES = {c: (0.0, float("inf")) for c in NREL_NUMERIC}
NREL_RANGES.update(feed_temperature_c=(0.0, 45.0), feed_pressure_bar=(0.0, 85.0),
                   reject_pressure_bar=(0.0, 85.0), backpressure_valve_pct=(0.0, 100.0))


def test_nrel_2h_matches_oracle():
    text = (ROOT / "data" / "nrel_2h.csv").read_text()
    start = datetime(2026, 1, 5, 8)
    for duration, step in ((7200, 600), (3600, 600), (7200, 3600)):
        _, rep, _ = both(text, start, duration, step, NREL_NUMERIC, NREL_RANGES)
        assert rep["missing"] == 0 and rep["invalid_value"] == 0



def test_cli_on_nrel_2h(tmp_path, capsys):
    out = tmp_path / "marks.csv"
    assert main([str(ROOT / "data" / "nrel_2h.csv"), str(out), "--interval", "10",
                 "--start", "2026-01-05 08:00:00", "--end", "2026-01-05 10:00:00",
                 "--columns", ",".join(NREL_NUMERIC)]) == 0
    assert "'ok': 12" in capsys.readouterr().out
    assert len(out.read_text().splitlines()) == 13


def test_defaults_and_window_validation():
    df, tcol = read_scada_csv(O.csv_text(["timestamp", "v"], O.series(D0, 3600)))
    sel, rep = select_exact(df, tcol, 10)  # start/end inferred
    assert rep["expected"] == 6 and rep["ok"] == 6 and rep["start"].startswith("2026-03-14T00:00")
    with pytest.raises(ValueError):
        select_exact(df, tcol, 7, D0, D0 + timedelta(days=1))
    with pytest.raises(ValueError):
        select_exact(df, tcol, 10, D0 + timedelta(minutes=5), D0 + timedelta(days=1))


def test_datetime_column_and_export(tmp_path):
    df = pd.DataFrame({"ts": pd.date_range(D0, periods=1201, freq="s"), "v": range(1201)})
    sel, rep = select_exact(df, "ts", 10, D0, D0 + timedelta(minutes=30))
    assert rep["ok"] == 3 and list(sel["v"]) == [0, 600, 1200]
    out = tmp_path / "o.csv"
    export_csv(sel, out)
    back = pd.read_csv(out)
    assert list(back["mark"]) == ["2026-03-14 00:00:00", "2026-03-14 00:10:00", "2026-03-14 00:20:00"]
