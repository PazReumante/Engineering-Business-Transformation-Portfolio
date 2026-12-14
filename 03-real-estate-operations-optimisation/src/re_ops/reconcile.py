"""Two-way reconciliation between appraisal orders and vendor invoices (RE-03).

Rules are specified in ``docs/reconciliation.md``. If the document and this
module disagree, the document wins and this module is the defect.

``detect`` reads a :class:`~re_ops.schema.Dataset` and returns every finding,
one per subject, in a fixed order. It never changes the dataset and never
decides anything: each finding is a question for a person (role ``billing``
or ``finance``), with a plain explanation and, where it applies, the
difference in cents.

``reconcile`` compares the findings with the exceptions already recorded in
the dataset: ``confirmed`` (detected and recorded), ``new`` (detected, not
recorded yet) and ``stale`` (recorded and still open, but no longer detected).

Standard library only. Money is ``int`` cents throughout.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .schema import Dataset, Decision, ExceptionKind, EXCEPTION_SUBJECT, RebateStatus

K = ExceptionKind

# Fixed order of the report: by kind in this order, then by subject id.
KIND_ORDER: Tuple[ExceptionKind, ...] = (
    K.DUPLICATE_INVOICE,
    K.ORPHAN_INVOICE_LINE,
    K.AMOUNT_MISMATCH,
    K.MISALLOCATION,
    K.STATE_OUT_OF_SYNC,
    K.ORDER_WITHOUT_INVOICE,
    K.REBATE_PENDING,
)


@dataclass(frozen=True)
class Finding:
    kind: ExceptionKind
    subject_id: str
    detail: str
    difference_cents: Optional[int] = None

    @property
    def subject_field(self) -> str:
        return EXCEPTION_SUBJECT[self.kind]


@dataclass(frozen=True)
class Report:
    findings: List[Finding]
    confirmed: List[Finding] = field(default_factory=list)
    new: List[Finding] = field(default_factory=list)
    stale: List[Tuple[str, str, str]] = field(default_factory=list)  # (exception_id, kind, subject_id)


def _sort(findings: List[Finding]) -> List[Finding]:
    return sorted(findings, key=lambda f: (KIND_ORDER.index(f.kind), f.subject_id))


def detect(ds: Dataset) -> List[Finding]:
    orders = {o.order_id: o for o in ds.appraisal_order}
    reports = {r.order_id for r in ds.valuation_report}
    paid = {p.invoice_id for p in ds.payment_event}
    rejected = _rejected_invoices(ds)

    allocs_by_line: Dict[str, List] = {}
    allocs_by_order: Dict[str, int] = {}
    for a in ds.cost_allocation:
        allocs_by_line.setdefault(a.line_id, []).append(a)
        allocs_by_order[a.order_id] = allocs_by_order.get(a.order_id, 0) + a.amount_cents

    out: List[Finding] = []

    # DUPLICATE_INVOICE: same vendor and invoice number; the first issued is the original.
    groups: Dict[Tuple[str, str], List] = {}
    for inv in ds.invoice:
        groups.setdefault((inv.vendor_id, inv.invoice_number.strip().upper()), []).append(inv)
    for group in groups.values():
        if len(group) < 2:
            continue
        group = sorted(group, key=lambda i: (i.issued_on, i.invoice_id))
        for dup in group[1:]:
            out.append(Finding(K.DUPLICATE_INVOICE, dup.invoice_id,
                               f"Same vendor and invoice number as {group[0].invoice_id}."))
    duplicates = {f.subject_id for f in out}

    for line in sorted(ds.invoice_line, key=lambda l: l.line_id):
        if line.invoice_id in duplicates:
            continue  # handled as a whole invoice; do not report its lines twice
        order = orders.get(line.order_ref)
        allocs = allocs_by_line.get(line.line_id, [])

        # ORPHAN_INVOICE_LINE: the vendor quotes an order that does not exist.
        if order is None:
            out.append(Finding(K.ORPHAN_INVOICE_LINE, line.line_id,
                               f"Order reference {line.order_ref} matches no appraisal order."))
            continue

        # AMOUNT_MISMATCH: the billed amount differs from the agreed fee.
        if line.amount_cents != order.fee_cents:
            out.append(Finding(K.AMOUNT_MISMATCH, line.line_id,
                               f"Billed {line.amount_cents} cents for {order.order_id}, agreed fee {order.fee_cents} cents.",
                               line.amount_cents - order.fee_cents))

        # MISALLOCATION: cost assigned to another order, or a paid line not fully allocated.
        wrong = sorted({a.order_id for a in allocs if a.order_id != line.order_ref})
        allocated = sum(a.amount_cents for a in allocs)
        if wrong:
            out.append(Finding(K.MISALLOCATION, line.line_id,
                               f"Line quotes {line.order_ref} but its cost is allocated to {', '.join(wrong)}."))
        elif line.invoice_id in paid and line.invoice_id not in rejected and allocated != line.amount_cents:
            out.append(Finding(K.MISALLOCATION, line.line_id,
                               f"Paid line allocated {allocated} of {line.amount_cents} cents.",
                               line.amount_cents - allocated))

    # STATE_OUT_OF_SYNC: cost allocated to an order whose report has not arrived.
    for order_id in sorted(allocs_by_order):
        if order_id in orders and order_id not in reports:
            out.append(Finding(K.STATE_OUT_OF_SYNC, order_id,
                               "Invoice allocated to an order with no valuation report yet."))

    # ORDER_WITHOUT_INVOICE: work delivered (report received) but nothing billed against it.
    billed_refs = {l.order_ref for l in ds.invoice_line if l.invoice_id not in duplicates and l.invoice_id not in rejected}
    for order_id in sorted(orders):
        if order_id in reports and allocs_by_order.get(order_id, 0) == 0 and order_id not in billed_refs:
            out.append(Finding(K.ORDER_WITHOUT_INVOICE, order_id,
                               "Valuation report received but no invoice line or allocation for this order."))

    # REBATE_PENDING: period closed on or before the cut-off date and not settled.
    for rb in sorted(ds.rebate, key=lambda r: r.rebate_id):
        if rb.status is RebateStatus.PENDING and rb.period_end <= ds.as_of:
            out.append(Finding(K.REBATE_PENDING, rb.rebate_id,
                               f"Rebate of {rb.amount_cents} cents for {rb.period_start}..{rb.period_end} not settled.",
                               rb.amount_cents))
    return _sort(out)


def _rejected_invoices(ds: Dataset) -> set:
    last: Dict[str, Decision] = {}
    for a in sorted(ds.approval_event, key=lambda a: (a.decided_on, a.approval_id)):
        last[a.invoice_id] = a.decision
    return {i for i, d in last.items() if d is Decision.REJECTED}


def reconcile(ds: Dataset) -> Report:
    findings = detect(ds)
    recorded = {}
    for x in ds.reconciliation_exception:
        if x.resolved_on is None:
            recorded[(x.kind, getattr(x, EXCEPTION_SUBJECT[x.kind]))] = x.exception_id
    found_keys = {(f.kind, f.subject_id) for f in findings}
    confirmed = [f for f in findings if (f.kind, f.subject_id) in recorded]
    new = [f for f in findings if (f.kind, f.subject_id) not in recorded]
    stale = sorted((xid, k.value, s) for (k, s), xid in recorded.items() if (k, s) not in found_keys)
    return Report(findings, confirmed, new, stale)
