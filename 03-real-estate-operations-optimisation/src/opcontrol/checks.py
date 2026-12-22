"""Today's control: automatic checks across operations, finance and payments.

The 2026 method reads one row at a time: a state, two day counts and an
alert. It cannot see a difference between two records of the same case, or
between the operational state and the money. These checks look at the whole
case and at every source it has (steps, amounts, payments and the total
recorded by the system), and turn each inconsistency into a finding for a
person to review. The code changes nothing and decides nothing.

Each check has an id, a plain question and the role that answers it.
Standard library only. Money is ``int`` cents throughout.
"""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Optional, Tuple

from .log import Case

OPERATIONS = "operaciones"
FINANCE = "finanzas"

PENALTY_WINDOW_DAYS = (59, 61)  # what the log shows between notification and penalty


@dataclass(frozen=True)
class Check:
    check_id: str
    title: str
    question: str
    owner: str
    test: Callable[[Case], Optional[str]]


@dataclass(frozen=True)
class Finding:
    check_id: str
    case_id: str
    detail: str


def _eur(cents: int) -> str:
    return f"{cents / 100:.2f}"


def _missing_amount(c: Case) -> Optional[str]:
    if c.amount is None:
        return "sin importe base"
    if c.amount == 0:
        return "importe base 0.00"
    return None


def _duplicate_event(c: Case) -> Optional[str]:
    return f"{c.duplicate_events} evento(s) repetido(s)" if c.duplicate_events else None


def _penalty_out_of_window(c: Case) -> Optional[str]:
    if c.penalty_date is None:
        return None
    if c.notified is None:
        return "recargo sin notificación previa"
    days = (c.penalty_date - c.notified).days
    lo, hi = PENALTY_WINDOW_DAYS
    return None if lo <= days <= hi else f"recargo a {days} días de la notificación"


def _collection_settled(c: Case) -> Optional[str]:
    if c.collection_date is None:
        return None
    bal = c.balance(c.collection_date)
    return f"saldo {_eur(bal)} al enviar a cobro" if bal <= 0 else None


def _collection_after_partial(c: Case) -> Optional[str]:
    if c.collection_date is None:
        return None
    paid = c.paid(c.collection_date)
    bal = c.balance(c.collection_date)
    if paid > 0 and bal > 0:
        return f"pagado {_eur(paid)}, saldo {_eur(bal)} al enviar a cobro"
    return None


def _overpaid(c: Case) -> Optional[str]:
    if not c.payments:
        return None
    bal = c.balance()
    return f"pagado de más {_eur(-bal)}" if bal < 0 else None


def _partial_open(c: Case) -> Optional[str]:
    if not c.payments or c.collection_date is not None or c.dismissed:
        return None
    bal = c.balance()
    return f"saldo abierto {_eur(bal)} sin envío a cobro" if bal > 0 else None


def _total_mismatch(c: Case) -> Optional[str]:
    if c.total_payment_recorded is None:
        return None
    paid = c.paid()
    if paid == c.total_payment_recorded:
        return None
    return f"suma de pagos {_eur(paid)}, total registrado {_eur(c.total_payment_recorded)}"


def _dismissed_with_money(c: Case) -> Optional[str]:
    if not c.dismissed:
        return None
    parts = []
    if c.payments:
        parts.append(f"pagos {_eur(c.paid())}")
    if c.collection_date is not None:
        parts.append("enviada a cobro")
    return ("anulada con " + " y ".join(parts)) if parts else None


def _collection_during_appeal(c: Case) -> Optional[str]:
    if c.collection_date is None:
        return None
    opened = [d for d in (c.appeal_date, c.judge_appeal_date) if d is not None and d <= c.collection_date]
    if not opened:
        return None
    if c.appeal_result_date is not None and c.appeal_result_date <= c.collection_date:
        return None
    return "enviada a cobro con un recurso sin resolver"


CHECKS: Tuple[Check, ...] = (
    Check("C01", "Importe base ausente o cero",
          "¿Falta registrar el importe de la obligación?", OPERATIONS, _missing_amount),
    Check("C02", "Evento repetido",
          "¿Se registró dos veces el mismo paso con la misma fecha e importes?", OPERATIONS, _duplicate_event),
    Check("C03", "Recargo fuera de plazo",
          "¿El recargo se aplicó sin notificación o fuera del plazo de pago?", OPERATIONS, _penalty_out_of_window),
    Check("C04", "Cobro con deuda saldada",
          "¿Se envió a cobro una obligación ya pagada?", FINANCE, _collection_settled),
    Check("C05", "Cobro tras pago parcial",
          "¿El importe enviado a cobro descuenta lo ya pagado?", FINANCE, _collection_after_partial),
    Check("C06", "Sobrepago",
          "¿Corresponde devolver o compensar lo pagado de más?", FINANCE, _overpaid),
    Check("C07", "Pago parcial sin cierre",
          "¿Qué paso sigue para el saldo que quedó abierto?", FINANCE, _partial_open),
    Check("C08", "Pagos distintos del total registrado",
          "¿Cuál de los dos registros de pago es el correcto?", FINANCE, _total_mismatch),
    Check("C09", "Anulada con pago o cobro",
          "¿Se devolvió el pago o se retiró el cobro de una obligación anulada?", FINANCE, _dismissed_with_money),
    Check("C10", "Cobro durante un recurso",
          "¿Se envió a cobro antes de resolver el recurso?", OPERATIONS, _collection_during_appeal),
)


def run(cases: Iterable[Case], checks: Iterable[Check] = CHECKS) -> List[Finding]:
    """Every finding, ordered by check and then by case id."""
    checks = tuple(checks)
    found: List[Finding] = []
    for c in sorted(cases, key=lambda x: x.case_id):
        for ch in checks:
            detail = ch.test(c)
            if detail is not None:
                found.append(Finding(ch.check_id, c.case_id, detail))
    order = {ch.check_id: i for i, ch in enumerate(checks)}
    found.sort(key=lambda f: (order[f.check_id], f.case_id))
    return found


def summary(findings: Iterable[Finding], checks: Iterable[Check] = CHECKS) -> List[Tuple[Check, int, int]]:
    """For each check: the check, its findings and the distinct cases."""
    counts: Dict[str, int] = {}
    cases: Dict[str, set] = {}
    for f in findings:
        counts[f.check_id] = counts.get(f.check_id, 0) + 1
        cases.setdefault(f.check_id, set()).add(f.case_id)
    return [(ch, counts.get(ch.check_id, 0), len(cases.get(ch.check_id, ()))) for ch in checks]


def to_csv(findings: Iterable[Finding], checks: Iterable[Check] = CHECKS) -> str:
    by_id = {ch.check_id: ch for ch in checks}
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["check_id", "check", "owner", "case_id", "detail"])
    for f in findings:
        ch = by_id[f.check_id]
        w.writerow([f.check_id, ch.title, ch.owner, f.case_id, f.detail])
    return out.getvalue()
