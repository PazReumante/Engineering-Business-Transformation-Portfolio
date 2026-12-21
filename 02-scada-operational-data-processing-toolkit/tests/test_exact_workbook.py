"""SCADA-04: the 2018 exact-mark output, recreated on the public NREL sample."""
import gzip
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit import exact_workbook as X  # noqa: E402

SAMPLE = ROOT / "data" / "nrel_2h.csv"


def test_filter_committed_sample():
    sheets, info = X.filter_export(SAMPLE)
    assert info["rows"] == 27605
    assert [(s["minutes"], s["marks"], s["ok"]) for s in info["summary"]] == [(10, 12, 12), (60, 2, 2)]
    ten = sheets[10]
    assert "run" not in ten.columns and "feed_pressure_bar" in ten.columns
    assert str(ten["mark"].iloc[1]) == "2026-01-05 08:10:00"


def test_gzip_input_and_workbook(tmp_path):
    gz = tmp_path / "s.csv.gz"
    gz.write_bytes(gzip.compress(SAMPLE.read_bytes()))
    sheets, info = X.filter_export(gz, (60,))
    X.write_workbook(tmp_path / "x.xlsx", sheets, info)
    from openpyxl import load_workbook
    wb = load_workbook(tmp_path / "x.xlsx")
    assert wb.sheetnames == ["Parameters", "Every 60 min"]
    assert wb["Every 60 min"]._charts


def test_workbook_without_chart_columns(tmp_path):
    src = tmp_path / "t.csv"
    src.write_text("timestamp,level\n2026-01-01 00:00:00,1\n2026-01-01 00:10:00,2\n")
    sheets, info = X.filter_export(src, (10,))
    X.write_workbook(tmp_path / "t.xlsx", sheets, info)
    from openpyxl import load_workbook
    assert not load_workbook(tmp_path / "t.xlsx")["Every 10 min"]._charts


def test_main(tmp_path, capsys):
    assert X.main([str(SAMPLE), str(tmp_path / "o.xlsx"), "--minutes", "30"]) == 0
    assert "'marks': 4" in capsys.readouterr().out


def test_no_empty_cells(tmp_path):
    """Every cell holds a value; where a mark has no reading, the cell says so."""
    src = tmp_path / "gap.csv"
    src.write_text("timestamp,level,flow\n2026-01-01 00:00:00,1,\n2026-01-01 00:10:00,2,3\n")
    sheets, info = X.filter_export(src, (10,))
    X.write_workbook(tmp_path / "g.xlsx", sheets, info)
    from openpyxl import load_workbook
    wb = load_workbook(tmp_path / "g.xlsx")
    for ws in wb:
        assert all(c.value is not None for row in ws.iter_rows() for c in row), ws.title
    rows = list(wb["Every 10 min"].iter_rows(values_only=True))
    assert rows[1][2:] == ("flow", 1, "no value (invalid_value)")
    assert rows[2][2] == "none"
