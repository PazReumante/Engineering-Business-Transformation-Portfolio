"""Regenerating every output, and the committed findings."""
import datetime as dt
from pathlib import Path

from opcontrol import build

ROOT = Path(__file__).resolve().parents[1]
TODAY = ROOT / "version-today-control-checks"


def test_last_event_of_the_log(cases):
    assert build.last_event(cases) == dt.date(2013, 6, 18)


def test_build_writes_all_outputs(tmp_path, capsys):
    assert build.main(["--today", str(tmp_path / "b")]) == 0
    out = capsys.readouterr().out
    assert "cases: 150370" in out and "findings: 10846" in out and "findings_on_ok: 1188" in out
    assert "operational_rows: 5906" in out and "urgent_2026: 3624" in out
    for name in (build.FINDINGS_FILE, build.SUMMARY_FILE):
        built = (tmp_path / "b" / name).read_text(encoding="utf-8")
        assert built == (TODAY / name).read_text(encoding="utf-8"), f"{name} is out of date"


def test_summary_counts_findings_on_rows_marked_ok():
    lines = (TODAY / build.SUMMARY_FILE).read_text(encoding="utf-8").splitlines()
    assert lines[0].endswith("findings,on_cases_marked_ok_in_2026")
    on_ok = {line.split(",")[0]: int(line.rsplit(",", 1)[1]) for line in lines[1:]}
    assert on_ok["C06"] == 1152 and sum(on_ok.values()) == 1188
