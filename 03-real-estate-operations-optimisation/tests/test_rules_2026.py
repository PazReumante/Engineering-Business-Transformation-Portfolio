"""The 2026 method, row by row: states, alert, action, priority and money."""
import collections
import datetime as dt

import pytest

from opcontrol import rules_2026 as r
from opcontrol.log import Case

D = dt.date
P = r.Parameters(cut=D(2012, 3, 31))


def case(**kw):
    c = Case("T", vehicle_class="A", created=D(2012, 1, 2), amount=3500)
    for k, v in kw.items():
        setattr(c, k, v)
    return c


@pytest.mark.parametrize("kw, expected", [
    ({}, r.CREATED),
    ({"sent": D(2012, 1, 20), "expense": 1100}, r.SENT),
    ({"sent": D(2012, 1, 20), "notified": D(2012, 2, 1)}, r.NOTIFIED),
    ({"notified": D(2012, 1, 5), "penalty_date": D(2012, 3, 5), "penalty_amount": 7000}, r.PENALTY),
    ({"payments": [(D(2012, 2, 1), 1000)]}, r.PARTIAL),
    ({"payments": [(D(2012, 2, 1), 3500)]}, r.PAID),
    ({"payments": [(D(2012, 5, 1), 3500)]}, r.CREATED),
    ({"appeal_date": D(2012, 2, 1)}, r.APPEAL),
    ({"judge_appeal_date": D(2012, 2, 1), "appeal_result_date": D(2012, 4, 1)}, r.APPEAL),
    ({"appeal_date": D(2012, 2, 1), "appeal_result_date": D(2012, 3, 1)}, r.CREATED),
    ({"collection_date": D(2012, 3, 1), "appeal_date": D(2012, 2, 1)}, r.COLLECTION),
    ({"dismissal": "G", "dismissal_date": D(2012, 3, 1)}, r.DISMISSED),
    ({"dismissal": "G", "dismissal_date": D(2012, 4, 1)}, r.CREATED),
])
def test_state_at_cut(kw, expected):
    assert r.state_at(case(**kw), P.cut) == expected


def test_no_state_before_creation():
    assert r.state_at(case(created=D(2012, 4, 1)), P.cut) is None
    assert r.days_between(None, P.cut) is None and r.days_between(D(2012, 4, 1), P.cut) is None


@pytest.mark.parametrize("state, created, notified, expected", [
    (r.APPEAL, 300, 200, r.BLOCKED),
    (r.COLLECTION, 300, 200, r.BLOCKED),
    (r.PAID, 300, 200, r.OK),
    (r.DISMISSED, 3, None, r.OK),
    (r.CREATED, 79, None, r.FOLLOW_UP),
    (r.CREATED, 80, None, r.URGENT),
    (r.NOTIFIED, 120, 49, r.FOLLOW_UP),
    (r.NOTIFIED, 120, 50, r.URGENT),
    (r.PENALTY, 200, 70, r.URGENT),
])
def test_alert_keeps_the_2026_order(state, created, notified, expected):
    assert r.alert(state, created, notified, P) == expected


def test_actions_and_priorities_follow_the_alert():
    assert [r.PRIORITY[a] for a in r.ALERTS] == [1, 1, 2, 4]
    assert set(r.ACTIONS) == set(r.ALERTS)


@pytest.mark.parametrize("total, paid, status", [
    (4600, 0, r.PENDING), (4600, 1000, r.FIN_PARTIAL), (4600, 4600, r.FIN_PAID), (4600, 5000, r.OVERPAID),
])
def test_financial_status(total, paid, status):
    assert r.financial_status(total, paid) == status


def test_cohort_rows_on_the_public_log(cases):
    co = r.cohort(cases, D(2011, 7, 1), D(2011, 12, 31))
    ops = r.operational_rows(co, P)
    fin = r.financial_rows(co, P)
    assert len(co) == len(ops) == 5906 and len(fin) == 4197
    assert [c.created for c in co] == sorted(c.created for c in co)
    assert collections.Counter(o.alert for o in ops) == {r.URGENT: 3624, r.OK: 1804, r.FOLLOW_UP: 289, r.BLOCKED: 189}
    assert collections.Counter(f.status for f in fin) == {r.PENDING: 3909, r.FIN_PARTIAL: 181, r.FIN_PAID: 99, r.OVERPAID: 8}
    assert all(f.total == f.base + f.expense and f.balance == f.total - f.paid for f in fin)
    assert all(o.action == r.ACTIONS[o.alert] and o.priority == r.PRIORITY[o.alert] for o in ops)


def test_rows_skip_cases_not_yet_created_or_not_mailed():
    early = r.Parameters(cut=D(2011, 12, 31))
    assert r.operational_rows([case()], early) == []
    assert r.financial_rows([case()], P) == []
