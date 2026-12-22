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


def _windows(ind, n_days, coverage=80):
    """Same windows as ventanasLargo() in index.html: n_days long from day 0, mean of the days with data."""
    days = [d[0] for rows in ind.values() for d in rows]
    first, last = min(0, *days), max(days)
    out = {}
    for train, rows in ind.items():
        by_day = {r[0]: r for r in rows}
        wins = []
        for start in range(first, last + 1, n_days):
            got = [by_day[k] for k in range(start, min(start + n_days - 1, last) + 1) if k in by_day]
            ok = bool(got) and len(got) / n_days * 100 >= coverage
            mean = [round(sum(r[j] for r in got) / len(got) * 100, 2) if ok else None for j in (1, 2, 3)]
            wins.append((start, len(got), ok, mean))
        out[train] = wins
    return out


def test_two_year_trend_uses_the_three_public_indicators():
    committed = json.loads((WEB / "eswrt.json").read_text())
    assert sorted(committed["ind"]) == ["A", "B", "C"]
    for train, rows in committed["ind"].items():
        assert len(rows) == 332
        dp = {d: v for d, v in committed["daily"][train]}
        assert all(dp[r[0]] == r[3] for r in rows)
        assert all(0 <= v <= 1 for r in rows for v in r[1:])


def test_two_year_trend_windows_at_15_days():
    w = _windows(json.loads((WEB / "eswrt.json").read_text())["ind"], 15)
    for train in "ABC":
        assert len(w[train]) == 52
        assert sum(ok for _, _, ok, _ in w[train]) == 18
    a = {start: (n, mean) for start, n, ok, mean in w["A"] if ok}
    assert a[495] == (12, [0.7, 46.39, 23.23])
    assert a[510] == (15, [0.0, 43.03, 24.71])


def test_page_has_the_two_year_trend_section():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert 'id="secLargo"' in html and "function ventanasLargo()" in html
    assert "'Tendencia 2 años'" in html
