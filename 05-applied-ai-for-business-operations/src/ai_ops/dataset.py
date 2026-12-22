"""Read the public Road Traffic Fine Management Process log and build one record per fine.

The log is the real record of an information system that managed road traffic
fines (de Leoni and Mannhardt, 2015, 4TU.ResearchData,
doi:10.4121/uuid:270fd440-1057-4fb9-89a9-b699b47990f5). The same file feeds case
03; this case reads it from there and does not keep a second copy.

The question: when a fine is mailed and is still unpaid, will it end in credit
collection? Every feature is known on the mailing date. The label is what the
log records afterwards. Standard library only.
"""
from __future__ import annotations

import csv
import datetime as dt
import gzip
from pathlib import Path
from typing import Dict, Iterable, Iterator, List, Optional, Tuple

DATA_FILE = (Path(__file__).resolve().parents[3] / "03-real-estate-operations-optimisation"
             / "data" / "road-traffic-fines" / "events.csv.gz")

CREATE = "Create Fine"
SEND = "Send Fine"
PAYMENT = "Payment"
COLLECTION = "Send for Credit Collection"
NOT_DISMISSED = "NIL"

FIRST_YEAR = 2000
TRAIN_LAST_YEAR = 2007
VALIDATION_YEAR = 2008
TEST_YEAR = 2009
LOG_END = dt.date(2013, 6, 18)

NUMERIC = ("amount", "expense", "points", "days_to_send")
CATEGORICAL = ("vehicle_class", "article")
Record = Dict[str, object]


def _cents(text: str) -> Optional[int]:
    return round(float(text) * 100) if text else None


def read_events(path: Path = DATA_FILE) -> Iterator[Dict[str, str]]:
    """Yield the log's rows as dictionaries, in case and time order."""
    with gzip.open(path, "rt", newline="", encoding="utf-8") as handle:
        yield from csv.DictReader(handle)


def build_records(events: Iterable[Dict[str, str]]) -> List[Record]:
    """One record per fine that was mailed, not dismissed and still unpaid on the mailing date."""
    cases: Dict[str, Dict[str, object]] = {}
    for row in events:
        case = cases.setdefault(row["case_id"], {"payments": []})
        activity, day = row["activity"], dt.date.fromisoformat(row["date"])
        if activity == CREATE:
            case.update(created=day, amount=_cents(row["amount"]), points=int(row["points"] or 0),
                        article=row["article"], vehicle_class=row["vehicle_class"],
                        dismissal=row["dismissal"])
        elif activity == SEND and "sent" not in case:
            case.update(sent=day, expense=_cents(row["expense"]) or 0)
        elif activity == PAYMENT:
            payments = case["payments"]
            assert isinstance(payments, list)
            payments.append(day)
        elif activity == COLLECTION and "collected" not in case:
            case["collected"] = day
    records: List[Record] = []
    for case_id, case in cases.items():
        created, sent = case.get("created"), case.get("sent")
        if not isinstance(created, dt.date) or not isinstance(sent, dt.date):
            continue
        payments = case["payments"]
        assert isinstance(payments, list)
        if case.get("dismissal") != NOT_DISMISSED or any(p <= sent for p in payments):
            continue
        amount, expense = case["amount"], case["expense"]
        assert isinstance(amount, int) and isinstance(expense, int)
        records.append({
            "case_id": case_id,
            "year": created.year,
            "amount": amount / 100,
            "expense": expense / 100,
            "points": case["points"],
            "days_to_send": (sent - created).days,
            "vehicle_class": case["vehicle_class"],
            "article": case["article"],
            "collection": int("collected" in case),
        })
    records.sort(key=lambda r: str(r["case_id"]))
    return records


def load(path: Path = DATA_FILE) -> List[Record]:
    """Records of the whole log (see ``build_records``)."""
    return build_records(read_events(path))


def split(records: Iterable[Record]) -> Tuple[List[Record], List[Record], List[Record]]:
    """Split by the year the fine was created: train 2000-2007, validation 2008, test 2009.

    Time order is kept so that the model is always scored on later fines than the ones it
    learned from. Fines created after 2009 are left out because many of them had not yet
    reached their end when the log closed on 2013-06-18.
    """
    train: List[Record] = []
    validation: List[Record] = []
    test: List[Record] = []
    for record in records:
        year = record["year"]
        assert isinstance(year, int)
        if FIRST_YEAR <= year <= TRAIN_LAST_YEAR:
            train.append(record)
        elif year == VALIDATION_YEAR:
            validation.append(record)
        elif year == TEST_YEAR:
            test.append(record)
    return train, validation, test
