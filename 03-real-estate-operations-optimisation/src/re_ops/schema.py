"""Data model for appraisal operations and their billing (RE-02).

The model is specified in ``docs/data-model.md``. If the document and this
module disagree, the document wins and this module is the defect.

Design points
-------------
* Sixteen entities, one frozen dataclass each, with the entity name used as
  the attribute name of :class:`Dataset`.
* Money is always an ``int`` number of euro cents (fields ending ``_cents``).
  Floats are rejected. Tax is out of scope: all amounts are net.
* Every identifier starts with ``SYN-``: the data is synthetic and says so.
* :func:`validate` only rejects data that **cannot exist** (broken keys,
  impossible state histories, overpayment...). Anomalies that do happen in
  real operations (orphan invoice lines, duplicate invoice numbers, pending
  rebates, amounts that do not match the order) must stay representable so
  that the reconciliation step (RE-03) can find them. They are not errors here.
* Standard library only. Python 3.9+.
"""
from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, fields
from enum import Enum
from typing import Any, Dict, List, NamedTuple, Optional, Tuple, cast

from .states import Appraisal, ClosureEvidence, InvalidTransition, State, Urgency, WorkStatus

ID_PREFIX = "SYN-"
_STATE_ORDER = tuple(State)


# --------------------------------------------------------------------------
# Enumerations
# --------------------------------------------------------------------------


class AssetType(str, Enum):
    DWELLING = "dwelling"
    COMMERCIAL = "commercial"


class DocumentCode(str, Enum):
    """Documents prepared before the value query (RE-01, A-03)."""

    LAND_REGISTRY_EXTRACT = "land_registry_extract"
    CADASTRAL_REFERENCE = "cadastral_reference"
    FLOOR_PLAN = "floor_plan"
    ENERGY_CERTIFICATE = "energy_certificate"
    PHOTOS = "photos"
    PROTECTED_HOUSING_DATA = "protected_housing_data"
    PARKING_DATA = "parking_data"


class AppliesWhen(str, Enum):
    ALWAYS = "always"
    PROTECTED_HOUSING = "protected_housing"
    HAS_PARKING = "has_parking"


class DocumentState(str, Enum):
    MISSING = "missing"
    RECEIVED = "received"
    EXPIRED = "expired"


class Decision(str, Enum):
    APPROVED = "approved"
    REJECTED = "rejected"


class Role(str, Enum):
    """Roles, never people."""

    OPERATIONS = "operations"
    BILLING = "billing"
    FINANCE = "finance"
    SYSTEM = "system"


class RebateStatus(str, Enum):
    PENDING = "pending"
    SETTLED = "settled"


class ExceptionKind(str, Enum):
    """Reconciliation exception types. Detection is RE-03's job."""

    ORDER_WITHOUT_INVOICE = "order_without_invoice"
    ORPHAN_INVOICE_LINE = "orphan_invoice_line"
    DUPLICATE_INVOICE = "duplicate_invoice"
    AMOUNT_MISMATCH = "amount_mismatch"
    STATE_OUT_OF_SYNC = "state_out_of_sync"
    MISALLOCATION = "misallocation"
    REBATE_PENDING = "rebate_pending"


class AuditAction(str, Enum):
    CREATE = "create"


# Which subject field a reconciliation exception points to, per kind.
EXCEPTION_SUBJECT: Dict[ExceptionKind, str] = {
    ExceptionKind.ORDER_WITHOUT_INVOICE: "order_id",
    ExceptionKind.ORPHAN_INVOICE_LINE: "line_id",
    ExceptionKind.DUPLICATE_INVOICE: "invoice_id",
    ExceptionKind.AMOUNT_MISMATCH: "line_id",
    ExceptionKind.STATE_OUT_OF_SYNC: "order_id",
    ExceptionKind.MISALLOCATION: "line_id",
    ExceptionKind.REBATE_PENDING: "rebate_id",
}
_SUBJECT_FIELDS = ("order_id", "invoice_id", "line_id", "rebate_id")


# --------------------------------------------------------------------------
# Entities (16)
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Asset:
    asset_id: str
    asset_type: AssetType
    protected_housing: bool
    has_parking: bool


@dataclass(frozen=True)
class Case:
    """One appraisal request for one asset. Mirrors ``states.Appraisal``."""

    case_id: str
    asset_id: str
    opened_on: _dt.date
    state: State
    urgency: Urgency
    works: WorkStatus


@dataclass(frozen=True)
class DocumentRequirement:
    requirement_id: str
    code: DocumentCode
    mandatory: bool
    applies_when: AppliesWhen
    max_age_days: Optional[int]


@dataclass(frozen=True)
class DocumentStatus:
    case_id: str
    requirement_id: str
    status: DocumentState
    received_on: Optional[_dt.date]


@dataclass(frozen=True)
class AppraisalOrder:
    """The order ("alta"). Its ``order_date`` is the only bridge to billing."""

    order_id: str
    case_id: str
    vendor_id: str
    order_date: _dt.date
    fee_cents: int


@dataclass(frozen=True)
class OperationalEvent:
    event_id: str
    case_id: str
    occurred_on: _dt.date
    from_state: State
    to_state: State


@dataclass(frozen=True)
class ValuationReport:
    report_id: str
    order_id: str
    received_on: _dt.date
    appraised_value_cents: int
    agreed_price_cents: int
    value_validated: bool
    systems_updated: bool


@dataclass(frozen=True)
class Vendor:
    """An appraisal firm. ``label`` is a synthetic name such as 'Synthetic firm A'."""

    vendor_id: str
    label: str
    lender_approved: bool


@dataclass(frozen=True)
class Invoice:
    """Invoice header. The total is derived from its lines (see invoice_total)."""

    invoice_id: str
    vendor_id: str
    invoice_number: str
    issued_on: _dt.date


@dataclass(frozen=True)
class InvoiceLine:
    """``order_ref`` is the order reference as written by the vendor.

    It is free text on purpose: a vendor can quote an order that does not
    exist. The resolved link to an order is a :class:`CostAllocation`.
    """

    line_id: str
    invoice_id: str
    line_no: int
    order_ref: str
    description: str
    amount_cents: int


@dataclass(frozen=True)
class CostAllocation:
    allocation_id: str
    line_id: str
    order_id: str
    amount_cents: int


@dataclass(frozen=True)
class ApprovalEvent:
    approval_id: str
    invoice_id: str
    decided_on: _dt.date
    decision: Decision
    role: Role


@dataclass(frozen=True)
class PaymentEvent:
    payment_id: str
    invoice_id: str
    paid_on: _dt.date
    amount_cents: int


@dataclass(frozen=True)
class Rebate:
    """Volume rebate ("rappel") owed by a vendor for a period.

    ``amount_cents = base_cents * rate_bp // 10000`` (basis points, rounded
    down to the cent).
    """

    rebate_id: str
    vendor_id: str
    period_start: _dt.date
    period_end: _dt.date
    rate_bp: int
    base_cents: int
    amount_cents: int
    status: RebateStatus
    settled_on: Optional[_dt.date]


@dataclass(frozen=True)
class ReconciliationException:
    exception_id: str
    kind: ExceptionKind
    opened_on: _dt.date
    resolved_on: Optional[_dt.date]
    note: str
    order_id: Optional[str] = None
    invoice_id: Optional[str] = None
    line_id: Optional[str] = None
    rebate_id: Optional[str] = None


@dataclass(frozen=True)
class AuditEvent:
    """``entity_id`` is the record key; composite keys are joined with '/'."""

    audit_id: str
    recorded_on: _dt.date
    entity: str
    entity_id: str
    action: AuditAction
    role: Role


# --------------------------------------------------------------------------
# Metadata: keys, relationships, unique constraints
# --------------------------------------------------------------------------


class EntitySpec(NamedTuple):
    cls: type
    key: Tuple[str, ...]


ENTITIES: Dict[str, EntitySpec] = {
    "asset": EntitySpec(Asset, ("asset_id",)),
    "case": EntitySpec(Case, ("case_id",)),
    "document_requirement": EntitySpec(DocumentRequirement, ("requirement_id",)),
    "document_status": EntitySpec(DocumentStatus, ("case_id", "requirement_id")),
    "appraisal_order": EntitySpec(AppraisalOrder, ("order_id",)),
    "operational_event": EntitySpec(OperationalEvent, ("event_id",)),
    "valuation_report": EntitySpec(ValuationReport, ("report_id",)),
    "vendor": EntitySpec(Vendor, ("vendor_id",)),
    "invoice": EntitySpec(Invoice, ("invoice_id",)),
    "invoice_line": EntitySpec(InvoiceLine, ("line_id",)),
    "cost_allocation": EntitySpec(CostAllocation, ("allocation_id",)),
    "approval_event": EntitySpec(ApprovalEvent, ("approval_id",)),
    "payment_event": EntitySpec(PaymentEvent, ("payment_id",)),
    "rebate": EntitySpec(Rebate, ("rebate_id",)),
    "reconciliation_exception": EntitySpec(ReconciliationException, ("exception_id",)),
    "audit_event": EntitySpec(AuditEvent, ("audit_id",)),
}


class Relationship(NamedTuple):
    """``child.fk -> parent``. ``parent_side`` is how many children one parent has."""

    child: str
    fk: str
    parent: str
    parent_side: str  # "0..N", "1..N" or "0..1"
    optional: bool = False


RELATIONSHIPS: Tuple[Relationship, ...] = (
    Relationship("case", "asset_id", "asset", "0..N"),
    Relationship("document_status", "case_id", "case", "1..N"),
    Relationship("document_status", "requirement_id", "document_requirement", "0..N"),
    Relationship("appraisal_order", "case_id", "case", "0..1"),
    Relationship("appraisal_order", "vendor_id", "vendor", "0..N"),
    Relationship("operational_event", "case_id", "case", "0..N"),
    Relationship("valuation_report", "order_id", "appraisal_order", "0..1"),
    Relationship("invoice", "vendor_id", "vendor", "0..N"),
    Relationship("invoice_line", "invoice_id", "invoice", "1..N"),
    Relationship("cost_allocation", "line_id", "invoice_line", "0..N"),
    Relationship("cost_allocation", "order_id", "appraisal_order", "0..N"),
    Relationship("approval_event", "invoice_id", "invoice", "0..N"),
    Relationship("payment_event", "invoice_id", "invoice", "0..N"),
    Relationship("rebate", "vendor_id", "vendor", "0..N"),
    Relationship("reconciliation_exception", "order_id", "appraisal_order", "0..N", True),
    Relationship("reconciliation_exception", "invoice_id", "invoice", "0..N", True),
    Relationship("reconciliation_exception", "line_id", "invoice_line", "0..N", True),
    Relationship("reconciliation_exception", "rebate_id", "rebate", "0..N", True),
)

# Natural keys that must be unique besides the primary key. Note what is NOT
# here: (invoice.vendor_id, invoice.invoice_number). A vendor can send the
# same invoice twice; that is a reconciliation finding, not a broken record.
UNIQUE: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("document_requirement", ("code",)),
    ("invoice_line", ("invoice_id", "line_no")),
    ("audit_event", ("entity", "entity_id", "action")),
)


@dataclass(frozen=True)
class Dataset:
    as_of: _dt.date
    asset: Tuple[Asset, ...] = ()
    case: Tuple[Case, ...] = ()
    document_requirement: Tuple[DocumentRequirement, ...] = ()
    document_status: Tuple[DocumentStatus, ...] = ()
    appraisal_order: Tuple[AppraisalOrder, ...] = ()
    operational_event: Tuple[OperationalEvent, ...] = ()
    valuation_report: Tuple[ValuationReport, ...] = ()
    vendor: Tuple[Vendor, ...] = ()
    invoice: Tuple[Invoice, ...] = ()
    invoice_line: Tuple[InvoiceLine, ...] = ()
    cost_allocation: Tuple[CostAllocation, ...] = ()
    approval_event: Tuple[ApprovalEvent, ...] = ()
    payment_event: Tuple[PaymentEvent, ...] = ()
    rebate: Tuple[Rebate, ...] = ()
    reconciliation_exception: Tuple[ReconciliationException, ...] = ()
    audit_event: Tuple[AuditEvent, ...] = ()

    def rows(self, entity: str) -> tuple:
        if entity not in ENTITIES:
            raise KeyError(entity)
        return getattr(self, entity)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def key_of(entity: str, record) -> str:
    return "/".join(str(getattr(record, f)) for f in ENTITIES[entity].key)


def applies(requirement: DocumentRequirement, asset: Asset) -> bool:
    if requirement.applies_when is AppliesWhen.PROTECTED_HOUSING:
        return asset.protected_housing
    if requirement.applies_when is AppliesWhen.HAS_PARKING:
        return asset.has_parking
    return True


def invoice_total(ds: Dataset, invoice_id: str) -> int:
    return sum(l.amount_cents for l in ds.invoice_line if l.invoice_id == invoice_id)


def rebate_amount(base_cents: int, rate_bp: int) -> int:
    return base_cents * rate_bp // 10000


def _is_cents(v) -> bool:
    return type(v) is int  # excludes bool and float


def _date_fields(cls) -> List[str]:
    return [f.name for f in fields(cls) if f.name.endswith("_on") or f.name in ("order_date", "period_start", "period_end")]


# --------------------------------------------------------------------------
# Integrity rules
# --------------------------------------------------------------------------


def validate(ds: Dataset) -> List[str]:
    """Return every integrity violation (empty list = valid). Never raises."""
    errors: List[str] = []
    errors += _check_columns(ds)
    errors += _check_keys(ds)
    errors += _check_relationships(ds)
    if errors:  # later rules assume keys and references are sound
        return errors
    errors += _check_documents(ds)
    errors += _check_case_lifecycle(ds)
    errors += _check_billing(ds)
    errors += _check_rebates(ds)
    errors += _check_exceptions(ds)
    errors += _check_audit(ds)
    return errors


def _check_columns(ds: Dataset) -> List[str]:
    errs = []
    for name, spec in ENTITIES.items():
        dates = _date_fields(spec.cls)
        for r in ds.rows(name):
            k = f"{name}[{key_of(name, r)}]"
            if not isinstance(r, spec.cls):
                errs.append(f"{k}: is not a {spec.cls.__name__}")
                continue
            for f in fields(cast(Any, r)):
                v = getattr(r, f.name)
                if f.name.endswith("_id") and v is not None and not str(v).startswith(ID_PREFIX):
                    errs.append(f"{k}.{f.name}: identifier must start with {ID_PREFIX}")
                if f.name.endswith("_cents"):
                    if not _is_cents(v):
                        errs.append(f"{k}.{f.name}: amounts must be int cents, got {type(v).__name__}")
                    elif v < 0:
                        errs.append(f"{k}.{f.name}: negative amount")
                if f.name in dates and v is not None:
                    if not isinstance(v, _dt.date) or isinstance(v, _dt.datetime):
                        errs.append(f"{k}.{f.name}: must be a date")
                    elif v > ds.as_of:
                        errs.append(f"{k}.{f.name}: {v} is after as_of {ds.as_of}")
    return errs


def _check_keys(ds: Dataset) -> List[str]:
    errs = []
    for name, spec in ENTITIES.items():
        seen = set()
        for r in ds.rows(name):
            k = tuple(getattr(r, f) for f in spec.key)
            if k in seen:
                errs.append(f"{name}: duplicate primary key {k}")
            seen.add(k)
    for name, cols in UNIQUE:
        seen = set()
        for r in ds.rows(name):
            k = tuple(getattr(r, c) for c in cols)
            if k in seen:
                errs.append(f"{name}: duplicate unique key {cols}={k}")
            seen.add(k)
    return errs


def _check_relationships(ds: Dataset) -> List[str]:
    errs = []
    for rel in RELATIONSHIPS:
        parents = {key_of(rel.parent, p) for p in ds.rows(rel.parent)}
        used: Dict[str, int] = {}
        for c in ds.rows(rel.child):
            v = getattr(c, rel.fk)
            if v is None:
                if not rel.optional:
                    errs.append(f"{rel.child}[{key_of(rel.child, c)}].{rel.fk}: required")
                continue
            if v not in parents:
                errs.append(f"{rel.child}[{key_of(rel.child, c)}].{rel.fk}={v}: no such {rel.parent}")
            used[v] = used.get(v, 0) + 1
        if rel.parent_side == "0..1":
            errs += [f"{rel.child}.{rel.fk}={v}: {rel.parent} allows at most one {rel.child}" for v, n in used.items() if n > 1]
        if rel.parent_side == "1..N":
            errs += [f"{rel.parent}[{p}]: needs at least one {rel.child}" for p in sorted(parents - set(used))]
    return errs


def _check_documents(ds: Dataset) -> List[str]:
    errs = []
    assets = {a.asset_id: a for a in ds.asset}
    for c in ds.case:
        expected = {r.requirement_id for r in ds.document_requirement if applies(r, assets[c.asset_id])}
        got = {d.requirement_id for d in ds.document_status if d.case_id == c.case_id}
        if got != expected:
            errs.append(f"case[{c.case_id}]: document rows {sorted(got)} != applicable requirements {sorted(expected)}")
    for d in ds.document_status:
        if (d.status is DocumentState.MISSING) != (d.received_on is None):
            errs.append(f"document_status[{d.case_id}/{d.requirement_id}]: received_on must be set unless missing")
    for r in ds.document_requirement:
        if r.max_age_days is not None and r.max_age_days <= 0:
            errs.append(f"document_requirement[{r.requirement_id}]: max_age_days must be positive")
    return errs


def _check_case_lifecycle(ds: Dataset) -> List[str]:
    """Replay each case's events through the RE-01 state machine."""
    errs = []
    orders = {o.case_id: o for o in ds.appraisal_order}
    reports = {r.order_id: r for r in ds.valuation_report}
    for c in ds.case:
        events = sorted((e for e in ds.operational_event if e.case_id == c.case_id), key=lambda e: _STATE_ORDER.index(e.from_state))
        order = orders.get(c.case_id)
        report = reports.get(order.order_id) if order else None
        a = Appraisal(c.case_id)
        last = c.opened_on
        for e in events:
            if e.from_state is not a.state:
                errs.append(f"case[{c.case_id}]: event {e.event_id} starts at {e.from_state.value}, case was at {a.state.value}")
                break
            if e.occurred_on < last:
                errs.append(f"case[{c.case_id}]: event {e.event_id} is dated before the previous step")
            last = e.occurred_on
            closure = None
            if report is not None:
                closure = ClosureEvidence(True, report.value_validated, report.systems_updated)
            try:
                a.transition(e.to_state, order_date=order.order_date if order else None, closure=closure)
            except InvalidTransition as exc:
                errs.append(f"case[{c.case_id}]: event {e.event_id} rejected by the state machine: {exc}")
                break
            if e.to_state is State.PENDING_VISIT and order is not None and order.order_date != e.occurred_on:
                errs.append(f"case[{c.case_id}]: order_date {order.order_date} != date the order was registered {e.occurred_on}")
        if a.state is not c.state:
            errs.append(f"case[{c.case_id}]: state {c.state.value} but events lead to {a.state.value}")
        registered = _STATE_ORDER.index(c.state) >= _STATE_ORDER.index(State.PENDING_VISIT)
        if registered != (order is not None):
            errs.append(f"case[{c.case_id}]: an order exists if and only if the case reached {State.PENDING_VISIT.value}")
        if report is not None and _STATE_ORDER.index(c.state) < _STATE_ORDER.index(State.REPORT_IN_PROGRESS):
            errs.append(f"case[{c.case_id}]: has a report before {State.REPORT_IN_PROGRESS.value}")
        if report is not None and order is not None and report.received_on < order.order_date:
            errs.append(f"valuation_report[{report.report_id}]: received before the order date")
    return errs


def _check_billing(ds: Dataset) -> List[str]:
    errs = []
    invoices = {i.invoice_id: i for i in ds.invoice}
    lines = {l.line_id: l for l in ds.invoice_line}
    orders = {o.order_id: o for o in ds.appraisal_order}
    for l in ds.invoice_line:
        if l.amount_cents == 0:
            errs.append(f"invoice_line[{l.line_id}]: amount must be positive")
    allocated: Dict[str, int] = {}
    for a in ds.cost_allocation:
        if a.amount_cents == 0:
            errs.append(f"cost_allocation[{a.allocation_id}]: amount must be positive")
        allocated[a.line_id] = allocated.get(a.line_id, 0) + a.amount_cents
        # A-05 (RE-01): a payment obligation only exists once the order date exists.
        if orders[a.order_id].order_date > invoices[lines[a.line_id].invoice_id].issued_on:
            errs.append(f"cost_allocation[{a.allocation_id}]: invoice issued before the order date")
    for line_id, total in allocated.items():
        if total > lines[line_id].amount_cents:
            errs.append(f"invoice_line[{line_id}]: allocated {total} > line amount {lines[line_id].amount_cents}")
    for ev in ds.approval_event:
        if ev.decided_on < invoices[ev.invoice_id].issued_on:
            errs.append(f"approval_event[{ev.approval_id}]: decided before the invoice was issued")
    paid: Dict[str, int] = {}
    for p in ds.payment_event:
        if p.amount_cents == 0:
            errs.append(f"payment_event[{p.payment_id}]: amount must be positive")
        paid[p.invoice_id] = paid.get(p.invoice_id, 0) + p.amount_cents
        prior = sorted((a for a in ds.approval_event if a.invoice_id == p.invoice_id and a.decided_on <= p.paid_on), key=lambda a: a.decided_on)
        if not prior or prior[-1].decision is not Decision.APPROVED:
            errs.append(f"payment_event[{p.payment_id}]: no approval in force on {p.paid_on}")
    for inv_id, total in paid.items():
        if total > invoice_total(ds, inv_id):
            errs.append(f"invoice[{inv_id}]: paid {total} > invoice total {invoice_total(ds, inv_id)}")
    return errs


def _check_rebates(ds: Dataset) -> List[str]:
    errs = []
    for r in ds.rebate:
        k = f"rebate[{r.rebate_id}]"
        if r.period_end < r.period_start:
            errs.append(f"{k}: period ends before it starts")
        if not (_is_cents(r.rate_bp) and 0 <= r.rate_bp <= 10000):
            errs.append(f"{k}: rate_bp must be an int between 0 and 10000")
        elif r.amount_cents != rebate_amount(r.base_cents, r.rate_bp):
            errs.append(f"{k}: amount {r.amount_cents} != base * rate = {rebate_amount(r.base_cents, r.rate_bp)}")
        if (r.status is RebateStatus.SETTLED) != (r.settled_on is not None):
            errs.append(f"{k}: settled_on must be set if and only if settled")
        if r.settled_on is not None and r.settled_on <= r.period_end:
            errs.append(f"{k}: settled before the period ended")
    return errs


def _check_exceptions(ds: Dataset) -> List[str]:
    errs = []
    for x in ds.reconciliation_exception:
        k = f"reconciliation_exception[{x.exception_id}]"
        want = EXCEPTION_SUBJECT[x.kind]
        set_fields = [f for f in _SUBJECT_FIELDS if getattr(x, f) is not None]
        if set_fields != [want]:
            errs.append(f"{k}: kind {x.kind.value} needs exactly {want}, has {set_fields}")
        if x.resolved_on is not None and x.resolved_on < x.opened_on:
            errs.append(f"{k}: resolved before it was opened")
        if not x.note.strip():
            errs.append(f"{k}: needs an explanatory note")
    return errs


def _check_audit(ds: Dataset) -> List[str]:
    errs = []
    audited = {(a.entity, a.entity_id) for a in ds.audit_event if a.action is AuditAction.CREATE}
    existing = set()
    for name in ENTITIES:
        if name == "audit_event":
            continue
        for r in ds.rows(name):
            existing.add((name, key_of(name, r)))
    for missing in sorted(existing - audited):
        errs.append(f"{missing[0]}[{missing[1]}]: no create audit event")
    for extra in sorted(audited - existing):
        errs.append(f"audit_event: refers to unknown {extra[0]}[{extra[1]}]")
    return errs

