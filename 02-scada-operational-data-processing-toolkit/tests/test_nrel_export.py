"""SCADA-04: NREL runs laid on one timeline as a SCADA-style export."""
import gzip
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit import nrel_export as N  # noqa: E402


def _fake_run(path, n, psi=500.0):
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame({"Index": range(n)})
    for src in N.COLUMNS:
        df[src] = psi if "(psi)" in src else (50.0 if "(mS/cm)" in src else 1.0)
    df.to_csv(path, index=False)


@pytest.fixture
def folder(tmp_path):
    _fake_run(tmp_path / "steady_state" / "steady_state.csv", 10)
    _fake_run(tmp_path / "ramp" / "ramp_a.csv", 8)
    return tmp_path


def test_build_export_units_and_timeline(folder):
    df = N.build_export(folder)
    assert len(df) == 18
    assert list(df["run"].unique()) == ["steady_state", "ramp_a"]
    assert df["timestamp"].iloc[0] == N.START
    assert df["timestamp"].iloc[9] == N.START + pd.Timedelta(seconds=2.25)
    second = df[df["run"] == "ramp_a"]["timestamp"].iloc[0]
    assert second == N.START + pd.Timedelta(minutes=10)   # next 10-minute mark
    assert df["feed_pressure_bar"].iloc[0] == pytest.approx(500 * N.PSI_TO_BAR, abs=1e-3)
    assert df["feed_conductivity_uscm"].iloc[0] == 50000
    assert df["feed_tds_est_mg_l"].iloc[0] == round(50 * N.G_L_PER_MS_CM * 1000)


def test_build_export_without_runs(tmp_path):
    with pytest.raises(FileNotFoundError):
        N.build_export(tmp_path)


def test_write_export_csv_and_gz(folder, tmp_path):
    df = N.build_export(folder)
    N.write_export(df, tmp_path / "a.csv")
    N.write_export(df, tmp_path / "a.csv.gz")
    text = (tmp_path / "a.csv").read_text()
    assert text.splitlines()[1].startswith("2026-01-05 08:00:00.000,")
    assert gzip.decompress((tmp_path / "a.csv.gz").read_bytes()).decode() == text


def test_main_with_hours(folder, tmp_path, capsys):
    out = tmp_path / "first.csv"
    assert N.main([str(folder), str(out), "--hours", str(5 / 3600)]) == 0
    assert len(pd.read_csv(out)) == 10 + 0   # only the first run fits in 5 seconds
    assert "10 rows, 1 runs" in capsys.readouterr().out


def test_committed_sample_is_the_first_two_hours():
    head = pd.read_csv(ROOT / "data" / "nrel_2h.csv", nrows=2)
    assert list(head.columns) == ["timestamp", *N.COLUMNS.values(), "feed_tds_est_mg_l", "run"]
    assert head["timestamp"].iloc[0] == "2026-01-05 08:00:00.000"
