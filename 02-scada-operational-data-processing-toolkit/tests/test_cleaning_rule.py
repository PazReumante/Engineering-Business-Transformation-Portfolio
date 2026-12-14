"""SCADA-04: the normalised-DP cleaning rule measured against the real cleanings in ESWRT."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit import cleaning_rule as C  # noqa: E402

ESWRT = ROOT / "data" / "eswrt"


def test_before_each_cleaning_on_eswrt():
    daily, cip = C.load(ESWRT)
    before = C.before_each_cleaning(daily, cip)
    assert len(before) == len(cip) == 18
    known = before["above_threshold"].dropna()
    assert (len(known), int(known.sum())) == (15, 12)


def test_operating_characteristic_on_eswrt():
    daily, cip = C.load(ESWRT)
    got = [C.operating_characteristic(daily, cip, t) for t in (0.10, 0.15, 0.20)]
    assert [(g["days_on_pct"], g["episodes"], g["episodes_ending_in_cleaning"], g["precision_pct"])
            for g in got] == [(72, 13, 4, 31), (50, 17, 7, 41), (31, 15, 7, 47)]


def test_episodes_merge_short_gaps():
    on = pd.Series([False, True, True, False] + [False] * 10 + [True] + [False] * 20 + [True],
                   index=range(36))
    assert C.episodes(on) == [[1, 14], [35, 35]]


def test_load_keeps_all_rows_without_n3_basis(tmp_path):
    pd.DataFrame({"train": ["A"], "day_index": [1], "basis": ["allrun"], "dp_pct": [0.2]}).to_csv(
        tmp_path / "derived_daily_indicator_table.csv", index=False)
    pd.DataFrame({"train": ["A"], "episode": ["A#1"], "day_index": [1], "stage": ["acid"]}).to_csv(
        tmp_path / "cip_campaign_ledger.csv", index=False)
    daily, cip = C.load(tmp_path)
    assert len(daily) == 1
    before = C.before_each_cleaning(daily, cip)   # no day before the cleaning
    assert before["above_threshold"].iloc[0] is None
    oc = C.operating_characteristic(daily.iloc[0:0], cip, 0.15)
    assert oc["days_on_pct"] is None and oc["precision_pct"] is None


def test_main(tmp_path, capsys):
    assert C.main([str(ESWRT), "--out", str(tmp_path / "b.csv")]) == 0
    assert "12 of 15 cleanings" in capsys.readouterr().out
    assert len(pd.read_csv(tmp_path / "b.csv")) == 18
    assert C.main([str(ESWRT)]) == 0
