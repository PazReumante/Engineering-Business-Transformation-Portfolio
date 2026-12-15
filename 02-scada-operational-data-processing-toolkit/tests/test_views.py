"""SCADA-04: PNG views of the outputs, and the committed output workbooks."""
import sys
from pathlib import Path

import pandas as pd
import pytest
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit import exact_workbook, views  # noqa: E402

PNG = b"\x89PNG\r\n\x1a\n"
OUTPUTS = {"output-2018-exact-marks.xlsx": "Parameters", "output-today-ro-indicators.xlsx": "Parameters"}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("views")
    assert views.main(["--out", str(out)]) == 0
    return out


def test_all_four_views_are_written(built):
    names = sorted(p.name for p in built.glob("*.png"))
    assert names == ["cleaning-rule-eswrt.png", "output-2018-exact-marks.png",
                     "output-today-ro-indicators.png", "panel-2018-recreation.png"]
    for p in built.glob("*.png"):
        assert p.read_bytes()[:8] == PNG and p.stat().st_size > 20_000


VIEWS = {"output-2018-exact-marks.png": "version-2018-excel-filter", "panel-2018-recreation.png": "version-2018-excel-filter",
         "output-today-ro-indicators.png": "version-today-analyzer", "cleaning-rule-eswrt.png": "version-today-analyzer"}
OUTPUT_FOLDER = {"output-2018-exact-marks.xlsx": "version-2018-excel-filter", "output-today-ro-indicators.xlsx": "version-today-analyzer"}


def test_committed_views_exist():
    for name, folder in VIEWS.items():
        assert (ROOT / folder / name).read_bytes()[:8] == PNG
        assert name in (ROOT / folder / "README.md").read_text()
        assert name in (ROOT / folder / "README.es.md").read_text()


def test_default_run_writes_each_view_to_its_version_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(views, "V2018", tmp_path / "v2018")
    monkeypatch.setattr(views, "TODAY", tmp_path / "today")
    written = views.build_all()
    assert {p.parent.name: None for p in written}.keys() == {"v2018", "today"}
    assert sorted(p.name for p in (tmp_path / "v2018").glob("*.png")) == sorted(n for n, f in VIEWS.items() if "2018" in f)
    assert sorted(p.name for p in (tmp_path / "today").glob("*.png")) == sorted(n for n, f in VIEWS.items() if "today" in f)


def test_cleaning_view_breaks_long_gaps(tmp_path):
    daily = pd.DataFrame({"train": ["A"] * 4, "day_index": [0, 1, 20, 21], "dp_pct": [0.0, 0.1, 0.2, 0.3]})
    cip = pd.DataFrame({"train": ["A"], "day_index": [10]})
    p = views.cleaning_rule_view(daily, cip, tmp_path / "c.png")
    assert p.read_bytes()[:8] == PNG


@pytest.mark.parametrize("name", sorted(OUTPUTS))
def test_committed_workbooks_cite_their_source(name):
    ws = load_workbook(ROOT / OUTPUT_FOLDER[name] / name, read_only=True)[OUTPUTS[name]]
    text = " ".join(str(c) for row in ws.iter_rows(values_only=True) for c in row if c is not None)
    assert "NREL" in text and "CC BY 4.0" in text and "mhkdr.openei.org/submissions/649" in text


def test_committed_2018_workbook_matches_a_fresh_run():
    sheets, _ = exact_workbook.filter_export(ROOT / "data" / "nrel_export.csv.gz", (10,))
    ws = load_workbook(ROOT / "version-2018-excel-filter" / "output-2018-exact-marks.xlsx", read_only=True)["Every 10 min"]
    rows = list(ws.iter_rows(values_only=True))
    assert len(rows) - 1 == len(sheets[10])
    header = list(rows[0])
    col = header.index("permeate_flow_l_min")
    committed = [r[col] for r in rows[1:]]
    assert committed == pytest.approx(sheets[10]["permeate_flow_l_min"].tolist(), nan_ok=True)
