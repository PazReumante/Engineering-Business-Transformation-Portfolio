"""The event log file and the case records built from it."""
import datetime as dt
import gzip

from opcontrol import log
from opcontrol.log import Case, build_cases, parse_rows

D = dt.date


def test_file_keeps_every_event_of_the_published_log():
    with gzip.open(log.DATA_FILE, "rt", encoding="utf-8") as fh:
        header = fh.readline().strip().split(",")
        events = sum(1 for _ in fh)
    assert header[:3] == ["case_id", "activity", "date"]
    assert events == 561_470  # event count declared in the log's metadata


def test_one_case_per_fine_and_known_activity_names(cases):
    assert len(cases) == 150_370  # case count declared in the log's metadata
    events = log.read_events()
    assert {e.activity for e in events} == set(log.ACTIVITIES)


def test_first_case_of_the_file(cases):
    c = cases["A1"]
    assert (c.created, c.sent, c.amount, c.expense) == (D(2006, 7, 24), D(2006, 12, 5), 3500, 1100)
    assert c.vehicle_class == "A" and c.article == 157 and c.dismissal == "NIL"
    assert not c.dismissed and c.payments == [] and c.due() == 4600 and c.balance() == 4600


def row(case_id, activity, date, **kw):
    base = {"case_id": case_id, "activity": activity, "date": date, "amount": "", "expense": "",
            "payment_amount": "", "total_payment_amount": "", "points": "", "article": "",
            "vehicle_class": "", "dismissal": ""}
    base.update(kw)
    return base


def test_build_case_from_rows_with_penalty_payments_and_repeat():
    rows = [
        row("X", log.CREATE, "2011-01-03", amount="35.00", article="7", vehicle_class="A", dismissal="NIL",
            points="0", total_payment_amount="0.00"),
        row("X", log.SEND, "2011-02-01", expense="11.00"),
        row("X", log.NOTIFY, "2011-02-10"),
        row("X", log.PENALTY, "2011-04-11", amount="70.00"),
        row("X", log.PAYMENT, "2011-04-20", payment_amount="40.00"),
        row("X", log.PAYMENT, "2011-04-20", payment_amount="40.00", total_payment_amount="81.00"),
        row("X", log.COLLECTION, "2012-06-01"),
        row("X", log.APPEAL_PREFECTURE, "2011-03-01"),
        row("X", log.APPEAL_RESULT, "2011-03-20", dismissal="G"),
        row("X", log.APPEAL_JUDGE, "2011-05-01"),
    ]
    c = build_cases(parse_rows(rows))["X"]
    assert c.duplicate_events == 1
    assert c.penalty_amount == 7000 and c.penalty_date == D(2011, 4, 11)
    assert c.paid() == 8000 and c.paid(D(2011, 4, 19)) == 0 and c.total_payment_recorded == 8100
    assert c.due(D(2011, 1, 31)) == 3500 and c.due(D(2011, 3, 1)) == 4600 and c.due() == 8100
    assert c.balance() == 100
    assert c.dismissed and c.dismissal == "G" and c.dismissal_date == D(2011, 3, 20)
    assert (c.appeal_date, c.appeal_result_date, c.judge_appeal_date, c.collection_date) == (
        D(2011, 3, 1), D(2011, 3, 20), D(2011, 5, 1), D(2012, 6, 1))


def test_empty_case_owes_nothing():
    c = Case("Y")
    assert c.due() == 0 and c.paid() == 0 and not c.dismissed
