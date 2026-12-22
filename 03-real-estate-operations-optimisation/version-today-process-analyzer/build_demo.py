"""Build the analyzer's example files from the public Road Traffic Fine log.

Cohort: every fine created from 1 January to 31 March 2009, with all of its
events (also those after March). Nothing is filtered inside the cohort,
nothing is changed and no value is invented.

- demo/events-2009q1.csv: one row per event (case, activity, date).
- demo/recorded-totals-2009q1.csv: per fine, the total payment that the system
  recorded (the last ``total_payment_amount`` in the log), when it recorded one.
- demo/payments-2009q1.csv: one row per Payment event, with its amount.

Comparing the last two files is the reconciliation that check C08 of
``opcontrol.checks`` runs over the whole log.

Standard library only. Run from this folder: ``python build_demo.py``.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
import io
from pathlib import Path
from typing import Dict, List

HERE = Path(__file__).resolve().parent
LOG = HERE.parent / "data" / "road-traffic-fines" / "events.csv.gz"
OUT = HERE / "demo"
START, END = dt.date(2009, 1, 1), dt.date(2009, 3, 31)

FILES = ("events-2009q1.csv", "recorded-totals-2009q1.csv", "payments-2009q1.csv")


def _rows() -> List[Dict[str, str]]:
    with gzip.open(LOG, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def build() -> Dict[str, str]:
    """The three files as text, keyed by file name."""
    rows = _rows()
    created = {r["case_id"]: dt.date.fromisoformat(r["date"]) for r in rows if r["activity"] == "Create Fine"}
    cohort = {c for c, d in created.items() if START <= d <= END}
    picked = [r for r in rows if r["case_id"] in cohort]

    ev, tot, pay = io.StringIO(), io.StringIO(), io.StringIO()
    we = csv.writer(ev, lineterminator="\n")
    we.writerow(["case_id", "activity", "date"])
    wp = csv.writer(pay, lineterminator="\n")
    wp.writerow(["case_id", "date", "payment_amount"])
    totals: Dict[str, str] = {}
    for r in picked:
        we.writerow([r["case_id"], r["activity"], r["date"]])
        if r["activity"] == "Payment":
            wp.writerow([r["case_id"], r["date"], r["payment_amount"]])
        if r["total_payment_amount"]:
            totals[r["case_id"]] = r["total_payment_amount"]
    wt = csv.writer(tot, lineterminator="\n")
    wt.writerow(["case_id", "recorded_total_payment"])
    for c in sorted(totals):
        wt.writerow([c, totals[c]])
    return dict(zip(FILES, (ev.getvalue(), tot.getvalue(), pay.getvalue())))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, text in build().items():
        (OUT / name).write_text(text, encoding="utf-8", newline="")
        print(name, text.count("\n") - 1, "rows")
