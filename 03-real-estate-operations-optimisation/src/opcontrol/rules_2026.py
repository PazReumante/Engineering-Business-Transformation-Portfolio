"""The 2026 control method, row by row, at a cut date.

This module is the reference for the formulas in the two 2026 workbooks
(``version-2026-excel-control/``): the tests compare every computed cell of
the recalculated workbooks with these functions.

Operational control: each case has a state (in 2026 typed by the team from a
list; here derived from the log), the days elapsed since its start and since
its notification, and three derived columns: alert, suggested action and
priority. Financial control: each obligation has a base amount, its expenses,
a total, what has been paid by the cut date, the balance and a financial
status.
"""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from .log import Case

# States, in the order of the validation list.
CREATED = "Creada"
SENT = "Enviada"
NOTIFIED = "Notificada"
PENALTY = "Con recargo"
PARTIAL = "Pago parcial"
PAID = "Pagada"
APPEAL = "En recurso"
COLLECTION = "En cobranza"
DISMISSED = "Anulada"
STATES = (CREATED, SENT, NOTIFIED, PENALTY, PARTIAL, PAID, APPEAL, COLLECTION, DISMISSED)

URGENT = "Urgente"
BLOCKED = "Bloqueado"
FOLLOW_UP = "Seguimiento"
OK = "OK"
ALERTS = (URGENT, BLOCKED, FOLLOW_UP, OK)

ACTIONS = {
    URGENT: "Contactar y priorizar la gestión",
    BLOCKED: "Revisar la incidencia y escalar",
    FOLLOW_UP: "Hacer seguimiento",
    OK: "Cerrar o archivar",
}
PRIORITY = {URGENT: 1, BLOCKED: 1, FOLLOW_UP: 2, OK: 4}

BLOCKED_STATES = (APPEAL, COLLECTION)
CLOSED_STATES = (PAID, DISMISSED)


@dataclass(frozen=True)
class Parameters:
    """The parameter cells of the operational workbook."""

    cut: dt.date
    notify_deadline_days: int = 90   # internal target from creation to notification
    payment_deadline_days: int = 60  # from notification to payment (seen in the log)
    warning_margin_days: int = 10    # days before a deadline that turn a case urgent


def _on(d: Optional[dt.date], cut: dt.date) -> bool:
    return d is not None and d <= cut


def state_at(case: Case, cut: dt.date) -> Optional[str]:
    """State of a case on ``cut``; None if the case did not exist yet."""
    if not _on(case.created, cut):
        return None
    if _on(case.collection_date, cut):
        return COLLECTION
    in_appeal = _on(case.appeal_date, cut) or _on(case.judge_appeal_date, cut)
    if in_appeal and not _on(case.appeal_result_date, cut):
        return APPEAL
    if case.dismissed and _on(case.dismissal_date, cut):
        return DISMISSED
    paid = case.paid(cut)
    if paid > 0:
        return PAID if case.balance(cut) <= 0 else PARTIAL
    if _on(case.penalty_date, cut):
        return PENALTY
    if _on(case.notified, cut):
        return NOTIFIED
    if _on(case.sent, cut):
        return SENT
    return CREATED


def days_between(start: Optional[dt.date], cut: dt.date) -> Optional[int]:
    if start is None or start > cut:
        return None
    return (cut - start).days


def alert(state: str, days_created: int, days_notified: Optional[int], p: Parameters) -> str:
    """Her rule, carried over: blocked and closed states first, then urgency
    by distance to the step's deadline, otherwise follow-up."""
    if state in BLOCKED_STATES:
        return BLOCKED
    if state in CLOSED_STATES:
        return OK
    if days_notified is None:
        remaining = p.notify_deadline_days - days_created
    else:
        remaining = p.payment_deadline_days - days_notified
    return URGENT if remaining <= p.warning_margin_days else FOLLOW_UP


@dataclass(frozen=True)
class OperationalRow:
    case_id: str
    category: str
    month: str
    created: dt.date
    notified: Optional[dt.date]
    state: str
    days_created: int
    days_notified: Optional[int]
    alert: str
    action: str
    priority: int


def operational_rows(cases: Iterable[Case], p: Parameters) -> List[OperationalRow]:
    rows = []
    for c in cases:
        state = state_at(c, p.cut)
        if state is None or c.created is None:
            continue
        dc = (p.cut - c.created).days
        dn = days_between(c.notified, p.cut)
        a = alert(state, dc, dn, p)
        rows.append(OperationalRow(
            case_id=c.case_id,
            category=c.vehicle_class,
            month=c.created.strftime("%Y-%m"),
            created=c.created,
            notified=c.notified if _on(c.notified, p.cut) else None,
            state=state,
            days_created=dc,
            days_notified=dn,
            alert=a,
            action=ACTIONS[a],
            priority=PRIORITY[a],
        ))
    return rows


PENDING = "Pendiente"
FIN_PARTIAL = "Parcial"
FIN_PAID = "Pagada"
OVERPAID = "Sobrepago"
FIN_STATUSES = (PENDING, FIN_PARTIAL, FIN_PAID, OVERPAID)


def financial_status(total: int, paid: int) -> str:
    if paid == 0:
        return PENDING
    balance = total - paid
    if balance > 0:
        return FIN_PARTIAL
    return FIN_PAID if balance == 0 else OVERPAID


@dataclass(frozen=True)
class FinancialRow:
    case_id: str
    category: str
    month: str
    issued: dt.date
    base: int
    expense: int
    total: int
    paid: int
    balance: int
    status: str
    operational_state: str


def financial_rows(cases: Iterable[Case], p: Parameters) -> List[FinancialRow]:
    """One row per obligation already issued (fine mailed) on the cut date.
    Fines paid on the spot, before mailing, never reach this register."""
    rows = []
    for c in cases:
        if not _on(c.sent, p.cut) or c.sent is None:
            continue
        state = state_at(c, p.cut)
        assert state is not None
        base = c.due(p.cut) - c.expense
        paid = c.paid(p.cut)
        total = base + c.expense
        rows.append(FinancialRow(
            case_id=c.case_id,
            category=c.vehicle_class,
            month=c.sent.strftime("%Y-%m"),
            issued=c.sent,
            base=base,
            expense=c.expense,
            total=total,
            paid=paid,
            balance=total - paid,
            status=financial_status(total, paid),
            operational_state=state,
        ))
    return rows


def cohort(cases: Dict[str, Case], start: dt.date, end: dt.date) -> List[Case]:
    """Cases created between ``start`` and ``end`` (inclusive), by date and id."""
    picked = [c for c in cases.values() if c.created is not None and start <= c.created <= end]
    return sorted(picked, key=lambda c: (c.created, c.case_id))
