"""Operational and financial KPIs for the appraisal process (RE-03).

Definitions are in ``docs/reconciliation.md`` (section 3) and follow the
repository's measurement rules: each KPI has a formula, a population and a
unit; percentiles use the nearest-rank method; money is ``int`` cents;
ratios are returned as ``(numerator, denominator)`` so that nobody averages
ratios by mistake. Results describe the synthetic dataset only.
"""
from __future__ import annotations

import math
from typing import Dict, List, Optional, Sequence

from .reconcile import detect
from .schema import Dataset, Decision, DocumentState, RebateStatus, applies
from .states import State


def percentile(values: Sequence[int], p: int) -> Optional[int]:
    """Nearest-rank percentile (p in 1..100). ``None`` for an empty list."""
    if not 1 <= p <= 100:
        raise ValueError("p must be between 1 and 100")
    if not values:
        return None
    ordered = sorted(values)
    rank = math.ceil(p / 100 * len(ordered))
    return ordered[rank - 1]


def _invoice_status(ds: Dataset) -> Dict[str, str]:
    paid: Dict[str, int] = {}
    for pmt in ds.payment_event:
        paid[pmt.invoice_id] = paid.get(pmt.invoice_id, 0) + pmt.amount_cents
    last: Dict[str, Decision] = {}
    for a in sorted(ds.approval_event, key=lambda a: (a.decided_on, a.approval_id)):
        last[a.invoice_id] = a.decision
    totals: Dict[str, int] = {}
    for line in ds.invoice_line:
        totals[line.invoice_id] = totals.get(line.invoice_id, 0) + line.amount_cents
    status = {}
    for inv in ds.invoice:
        d = last.get(inv.invoice_id)
        if d is Decision.REJECTED:
            status[inv.invoice_id] = "rejected"
        elif d is None:
            status[inv.invoice_id] = "pending_approval"
        elif paid.get(inv.invoice_id, 0) >= totals.get(inv.invoice_id, 0):
            status[inv.invoice_id] = "paid"
        else:
            status[inv.invoice_id] = "approved_unpaid"
    return status


def compute_kpis(ds: Dataset) -> dict:
    assets = {a.asset_id: a for a in ds.asset}
    open_cases = [c for c in ds.case if c.state is not State.CLOSED]
    closed = [c for c in ds.case if c.state is State.CLOSED]

    backlog: Dict[str, int] = {}
    for c in open_cases:
        backlog[c.state.value] = backlog.get(c.state.value, 0) + 1

    ages = [(ds.as_of - c.opened_on).days for c in open_cases]
    closing = {e.case_id: e.occurred_on for e in ds.operational_event if e.to_state is State.CLOSED}
    cycles = [(closing[c.case_id] - c.opened_on).days for c in closed if c.case_id in closing]

    mandatory = [r for r in ds.document_requirement if r.mandatory]
    docs = {(d.case_id, d.requirement_id): d for d in ds.document_status}
    expected = received = 0
    blocked = 0
    for c in ds.case:
        missing = False
        for r in mandatory:
            if not applies(r, assets[c.asset_id]):
                continue
            expected += 1
            d = docs.get((c.case_id, r.requirement_id))
            if d is not None and d.status is DocumentState.RECEIVED:
                received += 1
            else:
                missing = True
        if missing and c.state is not State.CLOSED:
            blocked += 1

    status = _invoice_status(ds)
    by_status = {"paid": 0, "approved_unpaid": 0, "pending_approval": 0, "rejected": 0}
    for s in status.values():
        by_status[s] += 1

    findings = detect(ds)
    flagged_lines = {f.subject_id for f in findings if f.subject_field == "line_id"}
    flagged_invoices = {f.subject_id for f in findings if f.subject_field == "invoice_id"}
    reconciled = unreconciled = 0
    for line in ds.invoice_line:
        if line.invoice_id in flagged_invoices or line.line_id in flagged_lines:
            unreconciled += line.amount_cents
        elif status.get(line.invoice_id) == "paid":
            reconciled += sum(a.amount_cents for a in ds.cost_allocation if a.line_id == line.line_id)

    exceptions: Dict[str, int] = {}
    for x in ds.reconciliation_exception:
        if x.resolved_on is None:
            exceptions[x.kind.value] = exceptions.get(x.kind.value, 0) + 1

    return {
        "as_of": ds.as_of.isoformat(),
        "cases_total": len(ds.case),
        "cases_open": len(open_cases),
        "cases_closed": len(closed),
        "cases_blocked": blocked,
        "backlog_by_state": dict(sorted(backlog.items())),
        "open_age_days": {"median": percentile(ages, 50), "p90": percentile(ages, 90)} if ages else {"median": None, "p90": None},
        "cycle_time_days": {"median": percentile(cycles, 50), "p90": percentile(cycles, 90)} if cycles else {"median": None, "p90": None},
        "document_completeness": (received, expected),
        "invoices_by_status": by_status,
        "reconciled_cents": reconciled,
        "unreconciled_cents": unreconciled,
        "exceptions_open_by_kind": dict(sorted(exceptions.items())),
        "findings": len(findings),
        "rebate_pending_cents": sum(r.amount_cents for r in ds.rebate if r.status is RebateStatus.PENDING),
    }


def _main(argv: Optional[List[str]] = None) -> int:  # pragma: no cover - CLI helper
    import json

    from .fixtures import build_dataset

    print(json.dumps(compute_kpis(build_dataset()), indent=2, ensure_ascii=False))
    for f in detect(build_dataset()):
        print(f"{f.kind.value:22} {f.subject_id:12} {f.detail}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(_main())
