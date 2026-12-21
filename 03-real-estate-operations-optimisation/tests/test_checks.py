"""Today's checks: each rule on a small case, then the totals on the public log."""
import csv
import datetime as dt
import io

import pytest

from opcontrol import checks as k
from opcontrol.log import Case

D = dt.date


def case(**kw):
    c = Case("T", vehicle_class="A", created=D(2011, 1, 1), amount=3500, sent=D(2011, 2, 1), expense=1100,
             notified=D(2011, 2, 10))
    for key, v in kw.items():
        setattr(c, key, v)
    return c


def only(c):
    return [(f.check_id, f.detail) for f in k.run([c])]


def test_a_clean_case_has_no_findings():
    assert only(case(payments=[(D(2011, 3, 1), 4600)], total_payment_recorded=4600)) == []


@pytest.mark.parametrize("kw, expected", [
    ({"amount": None}, [("C01", "sin importe base")]),
    ({"amount": 0, "expense": 0}, [("C01", "importe base 0.00")]),
    ({"duplicate_events": 2}, [("C02", "2 evento(s) repetido(s)")]),
    ({"penalty_date": D(2011, 6, 1), "penalty_amount": 7000}, [("C03", "recargo a 111 días de la notificación")]),
    ({"penalty_date": D(2011, 6, 1), "penalty_amount": 7000, "notified": None},
     [("C03", "recargo sin notificación previa")]),
    ({"payments": [(D(2011, 3, 1), 4600)], "collection_date": D(2012, 1, 1)},
     [("C04", "saldo 0.00 al enviar a cobro")]),
    ({"payments": [(D(2011, 3, 1), 600)], "collection_date": D(2012, 1, 1)},
     [("C05", "pagado 6.00, saldo 40.00 al enviar a cobro")]),
    ({"payments": [(D(2011, 3, 1), 5000)]}, [("C06", "pagado de más 4.00")]),
    ({"payments": [(D(2011, 3, 1), 600)]}, [("C07", "saldo abierto 40.00 sin envío a cobro")]),
    ({"payments": [(D(2011, 3, 1), 4600)], "total_payment_recorded": 4000},
     [("C08", "suma de pagos 46.00, total registrado 40.00")]),
    ({"dismissal": "G", "payments": [(D(2011, 3, 1), 4600)], "collection_date": D(2012, 1, 1)},
     [("C04", "saldo 0.00 al enviar a cobro"), ("C09", "anulada con pagos 46.00 y enviada a cobro")]),
    ({"dismissal": "G"}, []),
    ({"appeal_date": D(2011, 3, 1), "collection_date": D(2012, 1, 1)},
     [("C10", "enviada a cobro con un recurso sin resolver")]),
    ({"appeal_date": D(2011, 3, 1), "appeal_result_date": D(2011, 6, 1), "collection_date": D(2012, 1, 1)}, []),
    ({"appeal_date": D(2012, 3, 1), "collection_date": D(2012, 1, 1)}, []),
])
def test_each_check(kw, expected):
    assert only(case(**kw)) == expected


def test_penalty_inside_the_window_passes():
    assert only(case(penalty_date=D(2011, 4, 11), penalty_amount=7000)) == []


def test_findings_on_the_public_log(cases):
    findings = k.run(cases.values())
    by = {ch.check_id: (n, nc) for ch, n, nc in k.summary(findings)}
    assert by == {"C01": (36, 36), "C02": (0, 0), "C03": (0, 0), "C04": (3, 3), "C05": (2124, 2124),
                  "C06": (1186, 1186), "C07": (7300, 7300), "C08": (50, 50), "C09": (17, 17), "C10": (130, 130)}
    assert [f.check_id for f in findings] == sorted(f.check_id for f in findings)


def test_csv_has_one_row_per_finding():
    findings = k.run([case(payments=[(D(2011, 3, 1), 5000)])])
    rows = list(csv.reader(io.StringIO(k.to_csv(findings))))
    assert rows == [["check_id", "check", "owner", "case_id", "detail"],
                    ["C06", "Sobrepago", "finanzas", "T", "pagado de más 4.00"]]
