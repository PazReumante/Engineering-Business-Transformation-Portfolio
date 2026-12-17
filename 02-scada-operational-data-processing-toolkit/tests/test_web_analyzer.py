"""SCADA-06: the web analyzer in version-today-analyzer/ (the page itself runs in a browser, not in CI)."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "version-today-analyzer"
sys.path.insert(0, str(WEB))
import build_eswrt_json  # noqa: E402


def test_eswrt_json_is_rebuilt_from_the_public_log():
    committed = json.loads((WEB / "eswrt.json").read_text())
    assert committed == build_eswrt_json.build()
    assert len(committed["cip"]) == 18
    assert sorted(committed["daily"]) == ["A", "B", "C"]


def test_every_local_file_the_page_loads_exists():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    local = set(re.findall(r"""(?:src|href)="([^"#:]+)\"""", html))
    local |= set(re.findall(r"""(?:fetch|bajar)\('([^']+)'""", html))
    assert {"motor.js", "eswrt.json", "../data/nrel_export.csv.gz",
            "../version-2018-excel-filter/scada-reconstructed-workbook.xlsm",
            "../version-2018-excel-filter/output-2018-exact-marks.png"} <= local
    for rel in local:
        assert (WEB / rel).resolve().is_file(), rel


def test_page_sends_nothing_to_a_server():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert "method:" not in html and "XMLHttpRequest" not in html and "sendBeacon" not in html
