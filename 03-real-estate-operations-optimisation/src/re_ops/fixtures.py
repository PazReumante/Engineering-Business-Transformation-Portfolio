"""Deterministic synthetic dataset for RE (RE-02).

Everything here is invented from scratch. No record, name, amount or date
comes from a real company, person, lender or appraisal firm. Identifiers start
with ``SYN-`` and vendor labels say "Synthetic".

``build_dataset(seed)`` always returns the same dataset for the same seed.
The seed changes amounts, dates and the background cases; the named scenarios
in :data:`SCENARIOS` keep the same identifiers for every seed so that tests
and the reconciliation step (RE-03) can refer to them.
"""
from __future__ import annotations

import datetime as _dt
import random
from typing import Dict, List, Optional, Tuple

from .schema import (
    ENTITIES,
    AppliesWhen,
    AppraisalOrder,
    ApprovalEvent,
    Asset,
    AssetType,
    AuditAction,
    AuditEvent,
    Case,
    CostAllocation,
    Dataset,
    Decision,
    DocumentCode,
    DocumentRequirement,
    DocumentState,
    DocumentStatus,
    ExceptionKind,
    Invoice,
    InvoiceLine,
    OperationalEvent,
    PaymentEvent,
    Rebate,
    RebateStatus,
    ReconciliationException,
    Role,
    ValuationReport,
    Vendor,
    applies,
    key_of,
    rebate_amount,
)
from .states import State, Urgency, WorkStatus

DEFAULT_SEED = 20261210
AS_OF = _dt.date(2026, 6, 30)
_D = _dt.date
_ORDER = tuple(State)

# Ground truth for tests and RE-03. Identifiers are stable across seeds.
SCENARIOS: Dict[str, Tuple[str, ...]] = {
    "closed_cases": ("SYN-C-001", "SYN-C-002", "SYN-C-003", "SYN-C-004"),
    "in_flight_cases": ("SYN-C-005", "SYN-C-006", "SYN-C-007"),
    "blocked_cases": ("SYN-C-008", "SYN-C-009"),
    "paid_invoices": ("SYN-I-001", "SYN-I-002", "SYN-I-003"),
    "duplicate_invoice": ("SYN-I-004",),  # same vendor and number as SYN-I-002
    "orphan_invoice": ("SYN-I-005",),  # its line quotes an order that does not exist
    "orphan_order_ref": ("SYN-O-999",),
    "settled_rebate": ("SYN-RB-001",),
    "pending_rebate": ("SYN-RB-002",),
}

REQUIREMENTS: Tuple[DocumentRequirement, ...] = (
    DocumentRequirement("SYN-DR-01", DocumentCode.LAND_REGISTRY_EXTRACT, True, AppliesWhen.ALWAYS, 90),
    DocumentRequirement("SYN-DR-02", DocumentCode.CADASTRAL_REFERENCE, True, AppliesWhen.ALWAYS, None),
    DocumentRequirement("SYN-DR-03", DocumentCode.FLOOR_PLAN, True, AppliesWhen.ALWAYS, None),
    DocumentRequirement("SYN-DR-04", DocumentCode.ENERGY_CERTIFICATE, False, AppliesWhen.ALWAYS, None),
    DocumentRequirement("SYN-DR-05", DocumentCode.PHOTOS, True, AppliesWhen.ALWAYS, None),
    DocumentRequirement("SYN-DR-06", DocumentCode.PROTECTED_HOUSING_DATA, True, AppliesWhen.PROTECTED_HOUSING, None),
    DocumentRequirement("SYN-DR-07", DocumentCode.PARKING_DATA, True, AppliesWhen.HAS_PARKING, None),
)

VENDORS: Tuple[Vendor, ...] = (
    Vendor("SYN-V-001", "Synthetic appraisal firm A", True),
    Vendor("SYN-V-002", "Synthetic appraisal firm B", True),
    Vendor("SYN-V-003", "Synthetic appraisal firm C", False),
)

_REFERENCE_DATE = _D(2026, 1, 1)


class _Builder:
    def __init__(self, seed: int) -> None:
        self.rng = random.Random(seed)
        self.t: Dict[str, list] = {name: [] for name in ENTITIES}
        self.t["document_requirement"] = list(REQUIREMENTS)
        self.t["vendor"] = list(VENDORS)
        self.n: Dict[str, int] = {}
        self.dates: Dict[Tuple[str, str], _dt.date] = {}  # audit date per record

    def next_id(self, prefix: str, width: int = 3) -> str:
        self.n[prefix] = self.n.get(prefix, 0) + 1
        return f"SYN-{prefix}-{self.n[prefix]:0{width}d}"

    def add(self, entity: str, record, on: _dt.date) -> None:
        self.t[entity].append(record)
        self.dates[(entity, key_of(entity, record))] = on

    def days(self, lo: int, hi: int) -> _dt.timedelta:
        return _dt.timedelta(days=self.rng.randint(lo, hi))

    # -- cases ---------------------------------------------------------------

    def case(
        self,
        opened_on: _dt.date,
        target: State,
        vendor_id: Optional[str] = None,
        missing_doc: Optional[DocumentState] = None,
    ) -> Tuple[str, Optional[AppraisalOrder]]:
        rng = self.rng
        asset = Asset(
            self.next_id("A"),
            rng.choice([AssetType.DWELLING] * 4 + [AssetType.COMMERCIAL]),
            protected_housing=rng.random() < 0.2,
            has_parking=rng.random() < 0.4,
        )
        self.add("asset", asset, opened_on)
        case_id = self.next_id("C")
        urgency = Urgency.URGENT if rng.random() < 0.25 else Urgency.NORMAL
        works = rng.choice(list(WorkStatus))
        self.add("case", Case(case_id, asset.asset_id, opened_on, target, urgency, works), opened_on)

        for req in REQUIREMENTS:
            if not applies(req, asset):
                continue
            received: Optional[_dt.date]
            status, received = DocumentState.RECEIVED, opened_on - self.days(0, 10)
            if not req.mandatory and rng.random() < 0.5:
                status, received = DocumentState.MISSING, None
            if missing_doc is not None and req.code is DocumentCode.LAND_REGISTRY_EXTRACT:
                assert req.max_age_days is not None, "the land-registry extract has a maximum age"
                status = missing_doc
                received = None if missing_doc is DocumentState.MISSING else opened_on - _dt.timedelta(days=req.max_age_days + 5)
            self.add("document_status", DocumentStatus(case_id, req.requirement_id, status, received), received or opened_on)

        day, order = opened_on, None
        for src in _ORDER[: _ORDER.index(target)]:
            dst = _ORDER[_ORDER.index(src) + 1]
            day = day + self.days(1, 7)
            self.add("operational_event", OperationalEvent(self.next_id("E", 4), case_id, day, src, dst), day)
            if dst is State.PENDING_VISIT:
                if vendor_id is None:
                    raise ValueError(f"case {case_id}: a vendor is required to reach {State.PENDING_VISIT.value}")
                fee = rng.randrange(250, 451, 10) * 100
                order = AppraisalOrder(self.next_id("O"), case_id, vendor_id, day, fee)
                self.add("appraisal_order", order, day)
            if dst is State.CLOSED:
                price = rng.randrange(120_000, 400_001, 1_000) * 100
                assert order is not None, "a closed case always has an appraisal order"
                appraised = price * rng.randint(95, 105) // 100 // 100 * 100
                report = ValuationReport(self.next_id("R"), order.order_id, day, appraised, price, True, True)
                self.add("valuation_report", report, day)
        return case_id, order

    # -- billing -------------------------------------------------------------

    def invoice(self, vendor_id: str, number: str, issued_on: _dt.date, lines: List[Tuple[str, int]]) -> Tuple[str, List[str]]:
        inv = Invoice(self.next_id("I"), vendor_id, number, issued_on)
        self.add("invoice", inv, issued_on)
        line_ids = []
        for no, (order_ref, amount) in enumerate(lines, start=1):
            line = InvoiceLine(self.next_id("IL"), inv.invoice_id, no, order_ref, "Appraisal fee (synthetic)", amount)
            self.add("invoice_line", line, issued_on)
            line_ids.append(line.line_id)
        return inv.invoice_id, line_ids

    def approve(self, invoice_id: str, on: _dt.date, decision: Decision) -> None:
        self.add("approval_event", ApprovalEvent(self.next_id("AP"), invoice_id, on, decision, Role.BILLING), on)

    def pay(self, invoice_id: str, on: _dt.date, amount: int) -> None:
        self.add("payment_event", PaymentEvent(self.next_id("P"), invoice_id, on, amount), on)

    def allocate(self, line_id: str, order: AppraisalOrder, amount: int, on: _dt.date) -> None:
        self.add("cost_allocation", CostAllocation(self.next_id("CA"), line_id, order.order_id, amount), on)

    def exception(self, kind: ExceptionKind, on: _dt.date, note: str, **subject: str) -> None:
        x = ReconciliationException(self.next_id("X"), kind, on, None, note, **subject)
        self.add("reconciliation_exception", x, on)

    def paid_invoice(self, vendor_id: str, orders: List[AppraisalOrder], reports_on: _dt.date) -> Tuple[str, _dt.date]:
        issued = reports_on + self.days(1, 10)
        number = self.next_id("F")
        inv_id, line_ids = self.invoice(vendor_id, number, issued, [(o.order_id, o.fee_cents) for o in orders])
        for line_id, o in zip(line_ids, orders):
            self.allocate(line_id, o, o.fee_cents, issued)
        approved = issued + self.days(1, 5)
        self.approve(inv_id, approved, Decision.APPROVED)
        self.pay(inv_id, approved + self.days(1, 10), sum(o.fee_cents for o in orders))
        return inv_id, issued

    def rebate(self, vendor_id: str, start: _dt.date, end: _dt.date, rate_bp: int, settled_on: Optional[_dt.date]) -> str:
        paid = {p.invoice_id for p in self.t["payment_event"]}
        base = sum(
            l.amount_cents
            for inv in self.t["invoice"]
            if inv.vendor_id == vendor_id and start <= inv.issued_on <= end and inv.invoice_id in paid
            for l in self.t["invoice_line"]
            if l.invoice_id == inv.invoice_id
        )
        status = RebateStatus.SETTLED if settled_on else RebateStatus.PENDING
        rb = Rebate(self.next_id("RB"), vendor_id, start, end, rate_bp, base, rebate_amount(base, rate_bp), status, settled_on)
        self.add("rebate", rb, settled_on or end)
        return rb.rebate_id

    # -- audit ---------------------------------------------------------------

    def finish(self) -> Dataset:
        roles = {
            "document_requirement": Role.SYSTEM, "vendor": Role.SYSTEM,
            "invoice": Role.BILLING, "invoice_line": Role.BILLING, "cost_allocation": Role.BILLING,
            "approval_event": Role.BILLING, "reconciliation_exception": Role.BILLING,
            "payment_event": Role.FINANCE, "rebate": Role.FINANCE,
        }
        audit: List[AuditEvent] = []
        for name in ENTITIES:
            if name == "audit_event":
                continue
            for r in self.t[name]:
                k = key_of(name, r)
                on = self.dates.get((name, k), _REFERENCE_DATE)
                audit.append(AuditEvent(f"SYN-AU-{len(audit) + 1:04d}", on, name, k, AuditAction.CREATE, roles.get(name, Role.OPERATIONS)))
        self.t["audit_event"] = audit
        return Dataset(as_of=AS_OF, **{name: tuple(rows) for name, rows in self.t.items()})


def build_dataset(seed: int = DEFAULT_SEED, background_cases: int = 6) -> Dataset:
    """Build the synthetic dataset. Same seed and arguments, same dataset."""
    b = _Builder(seed)
    va, vb, _ = (v.vendor_id for v in VENDORS)

    # Successful cases: closed and paid. Vendor A in Q1, vendor B in Q2.
    orders: Dict[str, AppraisalOrder] = {}
    reports_on: Dict[str, _dt.date] = {}
    for opened, vendor in ((_D(2026, 1, 5), va), (_D(2026, 1, 12), va), (_D(2026, 4, 1), vb), (_D(2026, 4, 8), vb)):
        cid, order = b.case(opened + b.days(0, 3), State.CLOSED, vendor)
        assert order is not None, "a closed case always has an appraisal order"
        orders[cid] = order
        reports_on[cid] = next(r.received_on for r in b.t["valuation_report"] if r.order_id == order.order_id)

    # In flight, healthy: report in progress, visit scheduled, waiting for the order.
    b.case(_D(2026, 5, 4), State.REPORT_IN_PROGRESS, va)
    b.case(_D(2026, 5, 18), State.VISIT_SCHEDULED, vb)
    b.case(_D(2026, 6, 8), State.PENDING_ORDER)

    # Blocked: query not sent because the land-registry extract is missing or too old.
    b.case(_D(2026, 6, 15), State.PENDING_QUERY, missing_doc=DocumentState.MISSING)
    b.case(_D(2026, 6, 18), State.PENDING_QUERY, missing_doc=DocumentState.EXPIRED)

    # Paid invoices: one invoice with two lines for A, one invoice per order for B.
    c1, c2, c3, c4 = SCENARIOS["closed_cases"]
    b.paid_invoice(va, [orders[c1], orders[c2]], max(reports_on[c1], reports_on[c2]))
    i2, i2_issued = b.paid_invoice(vb, [orders[c3]], reports_on[c3])
    b.paid_invoice(vb, [orders[c4]], reports_on[c4])

    # Duplicate: vendor B sends SYN-I-002 again with the same number; rejected, not paid.
    first = next(i for i in b.t["invoice"] if i.invoice_id == i2)
    dup_on = i2_issued + b.days(3, 10)
    dup_id, _ = b.invoice(vb, first.invoice_number, dup_on, [(orders[c3].order_id, orders[c3].fee_cents)])
    b.approve(dup_id, dup_on + b.days(1, 3), Decision.REJECTED)
    b.exception(ExceptionKind.DUPLICATE_INVOICE, dup_on + b.days(1, 3), "Same vendor and invoice number as an earlier paid invoice.", invoice_id=dup_id)

    # Orphan: vendor A bills an order reference that does not exist. No allocation, not approved.
    orphan_on = _D(2026, 6, 1) + b.days(0, 10)
    _, (orphan_line,) = b.invoice(va, b.next_id("F"), orphan_on, [(SCENARIOS["orphan_order_ref"][0], b.rng.randrange(250, 451, 10) * 100)])
    b.exception(ExceptionKind.ORPHAN_INVOICE_LINE, orphan_on + b.days(1, 3), "Order reference on the invoice matches no appraisal order.", line_id=orphan_line)

    # Rebates: vendor A Q1 settled; vendor B Q2 pending at the cut-off date.
    b.rebate(va, _D(2026, 1, 1), _D(2026, 3, 31), 200, _D(2026, 4, 15))
    rb_pending = b.rebate(vb, _D(2026, 4, 1), _D(2026, 6, 30), 150, None)
    b.exception(ExceptionKind.REBATE_PENDING, AS_OF, "Rebate for the closed period not yet settled by the vendor.", rebate_id=rb_pending)

    # Background cases: healthy, in flight, random state; they vary with the seed.
    for _ in range(background_cases):
        target = b.rng.choice(_ORDER[:-1])
        bg_vendor = b.rng.choice((va, vb)) if _ORDER.index(target) >= _ORDER.index(State.PENDING_VISIT) else None
        b.case(AS_OF - b.days(45, 60), target, bg_vendor)

    return b.finish()
