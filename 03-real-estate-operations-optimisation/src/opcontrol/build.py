"""Regenerate the published outputs of both versions.

Usage, from the project folder::

    python -m opcontrol.build            # with src on PYTHONPATH

Writes the two 2026 workbooks (formulas without computed values; see
``version-2026-excel-control/BUILD.md`` for the recalculation step) and the
findings of today's checks.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
from pathlib import Path
from typing import Dict, List, Optional

from . import checks as k
from . import rules_2026 as r
from . import workbooks as w
from .log import DATA_FILE, Case, load_cases

PROJECT = Path(__file__).resolve().parents[2]
V2026 = PROJECT / "version-2026-excel-control"
TODAY = PROJECT / "version-today-control-checks"

COHORT = (dt.date(2011, 7, 1), dt.date(2011, 12, 31))
CUT = dt.date(2012, 3, 31)
OPS_FILE = "operational-control-2026.xlsx"
FIN_FILE = "financial-control-2026.xlsx"
FINDINGS_FILE = "findings.csv"
SUMMARY_FILE = "findings-summary.csv"


def last_event(cases: Dict[str, Case]) -> dt.date:
    """Date of the latest step or payment in the log."""
    dates: List[dt.date] = []
    for c in cases.values():
        dates.extend(d for d in (c.created, c.sent, c.notified, c.penalty_date, c.collection_date,
                                 c.appeal_date, c.appeal_result_date, c.judge_appeal_date) if d)
        dates.extend(d for d, _ in c.payments)
    return max(dates)


def closed_with_findings(cases: Dict[str, Case], findings: List[k.Finding]) -> Dict[str, int]:
    """Findings, by check, on cases that the 2026 alert marks OK at the end of the log."""
    p = r.Parameters(cut=last_event(cases))
    flagged = {f.case_id for f in findings}
    alerts = {row.case_id: row.alert for row in r.operational_rows((cases[c] for c in sorted(flagged)), p)}
    out: Dict[str, int] = {}
    for f in findings:
        if alerts.get(f.case_id) == r.OK:
            out[f.check_id] = out.get(f.check_id, 0) + 1
    return out


def summary_csv(findings: List[k.Finding], on_closed: Dict[str, int]) -> str:
    out = io.StringIO()
    wr = csv.writer(out, lineterminator="\n")
    wr.writerow(["check_id", "check", "question", "owner", "findings", "on_cases_marked_ok_in_2026"])
    for ch, n, _ in k.summary(findings):
        wr.writerow([ch.check_id, ch.title, ch.question, ch.owner, n, on_closed.get(ch.check_id, 0)])
    return out.getvalue()


def build(data: Path = DATA_FILE, v2026: Path = V2026, today: Path = TODAY) -> Dict[str, int]:
    cases = load_cases(data)
    cohort = r.cohort(cases, *COHORT)
    p = r.Parameters(cut=CUT)
    ops = r.operational_rows(cohort, p)
    fin = r.financial_rows(cohort, p)
    v2026.mkdir(parents=True, exist_ok=True)
    today.mkdir(parents=True, exist_ok=True)
    w.operational_workbook(ops, p).save(v2026 / OPS_FILE)
    w.financial_workbook(fin, CUT).save(v2026 / FIN_FILE)
    findings = k.run(cases.values())
    (today / FINDINGS_FILE).write_text(k.to_csv(findings), encoding="utf-8")
    on_closed = closed_with_findings(cases, findings)
    (today / SUMMARY_FILE).write_text(summary_csv(findings, on_closed), encoding="utf-8")
    return {"cases": len(cases), "operational_rows": len(ops), "financial_rows": len(fin),
            "findings": len(findings), "findings_on_ok": sum(on_closed.values())}


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", type=Path, default=DATA_FILE)
    ap.add_argument("--v2026", type=Path, default=V2026)
    ap.add_argument("--today", type=Path, default=TODAY)
    a = ap.parse_args(argv)
    for key, value in build(a.data, a.v2026, a.today).items():
        print(f"{key}: {value}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
