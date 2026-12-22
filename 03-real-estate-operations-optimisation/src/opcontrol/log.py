"""Read the event log and build one record per case.

The source is ``data/road-traffic-fines/events.csv.gz``: one row per event of
the public Road Traffic Fine Management Process log, in case and time order.
Each fine is a case that goes through creation, mailing, notification, a
penalty when it is not paid in time, payments, appeals and, at the end,
credit collection.

Standard library only. Money is ``int`` cents throughout.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional, Tuple

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "road-traffic-fines" / "events.csv.gz"

CREATE = "Create Fine"
SEND = "Send Fine"
NOTIFY = "Insert Fine Notification"
PENALTY = "Add penalty"
PAYMENT = "Payment"
COLLECTION = "Send for Credit Collection"
APPEAL_PREFECTURE = "Insert Date Appeal to Prefecture"
APPEAL_SENT = "Send Appeal to Prefecture"
APPEAL_RESULT = "Receive Result Appeal from Prefecture"
APPEAL_NOTIFIED = "Notify Result Appeal to Offender"
APPEAL_JUDGE = "Appeal to Judge"

ACTIVITIES = (
    CREATE, SEND, NOTIFY, PENALTY, PAYMENT, COLLECTION,
    APPEAL_PREFECTURE, APPEAL_SENT, APPEAL_RESULT, APPEAL_NOTIFIED, APPEAL_JUDGE,
)

NOT_DISMISSED = "NIL"


@dataclass(frozen=True)
class Event:
    case_id: str
    activity: str
    date: dt.date
    amount: Optional[int]
    expense: Optional[int]
    payment_amount: Optional[int]
    total_payment_amount: Optional[int]
    points: Optional[int]
    article: Optional[int]
    vehicle_class: str
    dismissal: str


@dataclass
class Case:
    """One fine, with the first date of each step and its money in cents."""

    case_id: str
    vehicle_class: str = ""
    article: Optional[int] = None
    created: Optional[dt.date] = None
    amount: Optional[int] = None
    sent: Optional[dt.date] = None
    expense: int = 0
    notified: Optional[dt.date] = None
    penalty_date: Optional[dt.date] = None
    penalty_amount: Optional[int] = None
    payments: List[Tuple[dt.date, int]] = field(default_factory=list)
    total_payment_recorded: Optional[int] = None
    appeal_date: Optional[dt.date] = None
    appeal_result_date: Optional[dt.date] = None
    judge_appeal_date: Optional[dt.date] = None
    collection_date: Optional[dt.date] = None
    dismissal: str = ""
    dismissal_date: Optional[dt.date] = None
    duplicate_events: int = 0

    def paid(self, cut: Optional[dt.date] = None) -> int:
        """Sum of payments made on or before ``cut`` (all of them if None)."""
        return sum(c for d, c in self.payments if cut is None or d <= cut)

    def due(self, cut: Optional[dt.date] = None) -> int:
        """What the offender owes on ``cut``: the fine, or the penalty once
        added, plus the mailing expense once the fine was sent."""
        def on(d: Optional[dt.date]) -> bool:
            return d is not None and (cut is None or d <= cut)

        base = self.penalty_amount if on(self.penalty_date) and self.penalty_amount is not None else self.amount
        return (base or 0) + (self.expense if on(self.sent) else 0)

    def balance(self, cut: Optional[dt.date] = None) -> int:
        """Due minus paid. Negative means more was paid than owed."""
        return self.due(cut) - self.paid(cut)

    @property
    def dismissed(self) -> bool:
        return self.dismissal not in ("", NOT_DISMISSED)


def _cents(text: str) -> Optional[int]:
    if text == "":
        return None
    return int(round(float(text) * 100))


def _int(text: str) -> Optional[int]:
    return None if text == "" else int(text)


def parse_rows(rows: Iterable[Dict[str, str]]) -> Iterator[Event]:
    for r in rows:
        yield Event(
            case_id=r["case_id"],
            activity=r["activity"],
            date=dt.date.fromisoformat(r["date"]),
            amount=_cents(r["amount"]),
            expense=_cents(r["expense"]),
            payment_amount=_cents(r["payment_amount"]),
            total_payment_amount=_cents(r["total_payment_amount"]),
            points=_int(r["points"]),
            article=_int(r["article"]),
            vehicle_class=r["vehicle_class"],
            dismissal=r["dismissal"],
        )


def read_events(path: Path = DATA_FILE) -> List[Event]:
    with gzip.open(path, "rt", encoding="utf-8", newline="") as fh:
        return list(parse_rows(csv.DictReader(fh)))


def _first(current: Optional[dt.date], new: dt.date) -> dt.date:
    return new if current is None or new < current else current


def build_cases(events: Iterable[Event]) -> Dict[str, Case]:
    """Group events by case. Keeps the first date of each step, every
    payment, and counts events repeated with the same activity, date and
    amounts (``duplicate_events``)."""
    cases: Dict[str, Case] = {}
    seen: Dict[str, set] = {}
    for e in events:
        c = cases.get(e.case_id)
        if c is None:
            c = cases[e.case_id] = Case(e.case_id)
            seen[e.case_id] = set()
        key = (e.activity, e.date, e.amount, e.expense, e.payment_amount)
        if key in seen[e.case_id]:
            c.duplicate_events += 1
        seen[e.case_id].add(key)
        if e.vehicle_class and not c.vehicle_class:
            c.vehicle_class = e.vehicle_class
        if e.article is not None and c.article is None:
            c.article = e.article
        if e.total_payment_amount is not None:
            c.total_payment_recorded = e.total_payment_amount
        if e.dismissal and e.dismissal != NOT_DISMISSED:
            c.dismissal = e.dismissal
            c.dismissal_date = _first(c.dismissal_date, e.date)
        elif e.dismissal == NOT_DISMISSED and not c.dismissal:
            c.dismissal = NOT_DISMISSED
        a = e.activity
        if a == CREATE:
            c.created = _first(c.created, e.date)
            if c.amount is None:
                c.amount = e.amount
        elif a == SEND:
            c.sent = _first(c.sent, e.date)
            if e.expense is not None and c.expense == 0:
                c.expense = e.expense
        elif a == NOTIFY:
            c.notified = _first(c.notified, e.date)
        elif a == PENALTY:
            c.penalty_date = _first(c.penalty_date, e.date)
            if c.penalty_amount is None:
                c.penalty_amount = e.amount
        elif a == PAYMENT:
            c.payments.append((e.date, e.payment_amount or 0))
        elif a == COLLECTION:
            c.collection_date = _first(c.collection_date, e.date)
        elif a == APPEAL_PREFECTURE:
            c.appeal_date = _first(c.appeal_date, e.date)
        elif a in (APPEAL_RESULT, APPEAL_NOTIFIED):
            c.appeal_result_date = _first(c.appeal_result_date, e.date)
        elif a == APPEAL_JUDGE:
            c.judge_appeal_date = _first(c.judge_appeal_date, e.date)
    return cases


def load_cases(path: Path = DATA_FILE) -> Dict[str, Case]:
    return build_cases(read_events(path))
