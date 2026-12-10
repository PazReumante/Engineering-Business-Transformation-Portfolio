import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit import VARIABLES, generate, injection_manifest  # noqa: E402
from scada_toolkit.generator import SENTINEL, SPECS  # noqa: E402


@pytest.fixture(scope="module")
def day():
    return generate()


def test_reproducible_same_seed(day):
    pd.testing.assert_frame_equal(day, generate())


def test_different_seed_differs(day):
    assert not day["feed_flow_m3h"].equals(generate(seed=7)["feed_flow_m3h"])


def test_row_count_and_columns(day):
    assert len(day) == 86400
    assert list(day.columns) == ["timestamp", *VARIABLES, "injected"]


def test_variable_subset():
    df = generate(hours=0.5, variables=["feed_flow_m3h"])
    assert list(df.columns) == ["timestamp", "feed_flow_m3h", "injected"]
    assert len(df) == 1800


def test_bad_variable():
    with pytest.raises(ValueError):
        generate(variables=["nope"])


def test_midnight_crossing(day):
    ts = day["timestamp"]
    assert ts.iloc[0].date() != ts.iloc[-1].date()
    row = day[ts == pd.Timestamp("2026-03-15 00:00:00")]
    assert len(row) == 1 and "midnight" in row["injected"].iloc[0]


def test_duplicates_marked_and_identical(day):
    d = day[day["injected"].str.contains("duplicate")]
    assert len(d) > 0
    for i in d.index:
        a = day.drop(columns="injected").loc[i - 1].to_numpy()
        b = day.drop(columns="injected").loc[i].to_numpy()
        assert all((x == y) or (pd.isna(x) and pd.isna(y)) for x, y in zip(a, b))
    assert day["timestamp"].duplicated().sum() == len(d)


def test_gaps_marked_and_match_missing(day):
    clean = day[day["injected"] != "duplicate"]
    diffs = clean["timestamp"].diff().dt.total_seconds().dropna()
    missing = int((diffs[diffs > 1] - 1).sum())
    tagged = day[day["injected"].str.contains("gap_before")]
    n_tag = sum(int(t.split(":")[1].split(";")[0]) for t in tagged["injected"].str.extract(r"(gap_before:\d+)")[0])
    assert missing > 0 and missing == n_tag
    assert (day["injected"] == "duplicate").sum() == missing  # row count preserved


def test_invalid_values_marked(day):
    marks = day["injected"]
    for kind in ["invalid_sentinel", "invalid_out_of_range", "invalid_nan"]:
        assert marks.str.contains(kind).any()
    vals = day[VARIABLES]
    bad = (vals == SENTINEL) | vals.isna() | pd.concat(
        [(vals[c] > SPECS[c].hi) | (vals[c] < SPECS[c].lo) for c in VARIABLES], axis=1)
    bad_rows = bad.any(axis=1)
    assert set(day.index[bad_rows]) == set(day.index[marks.str.contains("invalid")])


def test_clean_rows_within_range():
    df = generate(inject=False)
    assert (df["injected"] == "").all() and len(df) == 86400
    for c in VARIABLES:
        assert df[c].between(SPECS[c].lo, SPECS[c].hi).all(), c
    assert df["timestamp"].is_monotonic_increasing
    assert df["timestamp"].diff().dropna().eq(pd.Timedelta(seconds=1)).all()


def test_physical_consistency():
    df = generate(inject=False, hours=2)
    assert ((df.feed_flow_m3h - df.permeate_flow_m3h - df.concentrate_flow_m3h).abs() < 3).all()
    assert (df.permeate_conductivity_uscm < df.feed_conductivity_uscm / 10).all()
    assert (df.feed_pressure_bar > df.concentrate_pressure_bar).all()


def test_manifest(day):
    m = injection_manifest(day)
    assert len(m) == (day["injected"] != "").sum()


def test_sample_csv_matches_generator():
    p = ROOT / "data" / "sample_24h.csv"
    if not p.exists():
        pytest.skip("sample not generated")
    csv = pd.read_csv(p, parse_dates=["timestamp"], keep_default_na=False, na_values=[""] )
    csv["injected"] = csv["injected"].fillna("")
    ref = generate()
    assert len(csv) == 86400
    buf = io.StringIO()
    ref.to_csv(buf, index=False)
    assert p.read_text() == buf.getvalue()
