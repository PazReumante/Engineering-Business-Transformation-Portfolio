import dataclasses as dc
import datetime as dt
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from re_ops import fixtures as fx  # noqa: E402
from re_ops.schema import (  # noqa: E402
    ENTITIES, RELATIONSHIPS, AppraisalOrder, Decision, DocumentState, ExceptionKind,
    OperationalEvent, PaymentEvent, RebateStatus, State, invoice_total, validate,
)

DS = fx.build_dataset()
S = fx.SCENARIOS

EXPECTED_ENTITIES = [
    "asset", "case", "document_requirement", "document_status", "appraisal_order",
    "operational_event", "valuation_report", "vendor", "invoice", "invoice_line",
    "cost_allocation", "approval_event", "payment_event", "rebate",
    "reconciliation_exception", "audit_event",
]


def by_id(entity, value):
    key = ENTITIES[entity].key[0]
    return next(r for r in DS.rows(entity) if getattr(r, key) == value)


def mutate(entity, index=0, extra=(), **changes):
    """Copy of DS with one record changed (or appended) in one entity."""
    rows = list(DS.rows(entity))
    if changes:
        rows[index] = dc.replace(rows[index], **changes)
    rows.extend(extra)
    return dc.replace(DS, **{entity: tuple(rows)})


def drop(entity, pred):
    return dc.replace(DS, **{entity: tuple(r for r in DS.rows(entity) if not pred(r))})


class SchemaTests(unittest.TestCase):
    def test_sixteen_entities(self):
        self.assertEqual(list(ENTITIES), EXPECTED_ENTITIES)
        self.assertEqual([f.name for f in dc.fields(DS)][1:], EXPECTED_ENTITIES)

    def test_every_entity_has_rows(self):
        for name in ENTITIES:
            self.assertTrue(DS.rows(name), name)

    def test_relationships_reference_known_fields(self):
        for rel in RELATIONSHIPS:
            self.assertIn(rel.fk, [f.name for f in dc.fields(ENTITIES[rel.child].cls)], rel)
            self.assertIn(rel.parent, ENTITIES)
            self.assertIn(rel.parent_side, ("0..N", "1..N", "0..1"))


class FixtureTests(unittest.TestCase):
    def test_default_dataset_is_valid(self):
        self.assertEqual(validate(DS), [])

    def test_valid_for_many_seeds(self):
        for seed in range(40):
            self.assertEqual(validate(fx.build_dataset(seed)), [], seed)

    def test_deterministic(self):
        self.assertEqual(fx.build_dataset(7), fx.build_dataset(7))
        self.assertEqual(fx.build_dataset(), DS)
        self.assertNotEqual(fx.build_dataset(7), fx.build_dataset(8))

    def test_scenario_ids_are_stable_across_seeds(self):
        for seed in (1, 2, 3):
            ds = fx.build_dataset(seed)
            ids = {r.case_id for r in ds.case} | {r.invoice_id for r in ds.invoice} | {r.rebate_id for r in ds.rebate}
            for group, values in S.items():
                if group != "orphan_order_ref":
                    self.assertTrue(set(values) <= ids, (seed, group))

    def test_amounts_are_int_cents(self):
        for name in ENTITIES:
            for r in DS.rows(name):
                for f in dc.fields(r):
                    if f.name.endswith("_cents"):
                        self.assertIs(type(getattr(r, f.name)), int, (name, f.name))

    def test_all_identifiers_and_labels_are_synthetic(self):
        for name in ENTITIES:
            for r in DS.rows(name):
                for f in dc.fields(r):
                    v = getattr(r, f.name)
                    if f.name.endswith("_id") and v is not None:
                        self.assertTrue(v.startswith("SYN-"), (name, f.name, v))
        for v in DS.vendor:
            self.assertTrue(v.label.startswith("Synthetic "), v.label)


class ScenarioTests(unittest.TestCase):
    def test_closed_cases_have_report_and_paid_invoice(self):
        paid = {p.invoice_id for p in DS.payment_event}
        for cid in S["closed_cases"]:
            self.assertIs(by_id("case", cid).state, State.CLOSED)
            order = next(o for o in DS.appraisal_order if o.case_id == cid)
            report = next(r for r in DS.valuation_report if r.order_id == order.order_id)
            self.assertTrue(report.value_validated and report.systems_updated)
            lines = [a.line_id for a in DS.cost_allocation if a.order_id == order.order_id]
            invoices = {by_id("invoice_line", l).invoice_id for l in lines}
            self.assertTrue(invoices & paid, cid)

    def test_blocked_cases_lack_a_valid_mandatory_document(self):
        mandatory = {r.requirement_id for r in DS.document_requirement if r.mandatory}
        for cid in S["blocked_cases"]:
            self.assertIs(by_id("case", cid).state, State.PENDING_QUERY)
            bad = [d for d in DS.document_status if d.case_id == cid and d.requirement_id in mandatory and d.status is not DocumentState.RECEIVED]
            self.assertTrue(bad, cid)
        statuses = {d.status for d in DS.document_status if d.case_id in S["blocked_cases"]}
        self.assertTrue({DocumentState.MISSING, DocumentState.EXPIRED} <= statuses)

    def test_no_other_case_is_blocked(self):
        mandatory = {r.requirement_id for r in DS.document_requirement if r.mandatory}
        for d in DS.document_status:
            if d.case_id not in S["blocked_cases"] and d.requirement_id in mandatory:
                self.assertIs(d.status, DocumentState.RECEIVED, d)

    def test_duplicate_invoice(self):
        (dup_id,) = S["duplicate_invoice"]
        dup, original = by_id("invoice", dup_id), by_id("invoice", "SYN-I-002")
        self.assertEqual((dup.vendor_id, dup.invoice_number), (original.vendor_id, original.invoice_number))
        self.assertNotIn(dup_id, {p.invoice_id for p in DS.payment_event})
        self.assertEqual([a.decision for a in DS.approval_event if a.invoice_id == dup_id], [Decision.REJECTED])
        self.assertIn((ExceptionKind.DUPLICATE_INVOICE, dup_id), {(x.kind, x.invoice_id) for x in DS.reconciliation_exception})

    def test_orphan_invoice(self):
        (inv_id,) = S["orphan_invoice"]
        lines = [l for l in DS.invoice_line if l.invoice_id == inv_id]
        self.assertEqual([l.order_ref for l in lines], list(S["orphan_order_ref"]))
        self.assertNotIn(S["orphan_order_ref"][0], {o.order_id for o in DS.appraisal_order})
        self.assertFalse({a.line_id for a in DS.cost_allocation} & {l.line_id for l in lines})
        self.assertNotIn(inv_id, {p.invoice_id for p in DS.payment_event})
        self.assertIn(lines[0].line_id, {x.line_id for x in DS.reconciliation_exception if x.kind is ExceptionKind.ORPHAN_INVOICE_LINE})

    def test_rebates(self):
        settled, pending = by_id("rebate", S["settled_rebate"][0]), by_id("rebate", S["pending_rebate"][0])
        self.assertIs(settled.status, RebateStatus.SETTLED)
        self.assertIs(pending.status, RebateStatus.PENDING)
        self.assertIsNone(pending.settled_on)
        for rb in (settled, pending):
            self.assertGreater(rb.base_cents, 0)
            self.assertEqual(rb.amount_cents, rb.base_cents * rb.rate_bp // 10000)

    def test_paid_invoices_are_paid_in_full(self):
        for inv in S["paid_invoices"]:
            self.assertEqual(sum(p.amount_cents for p in DS.payment_event if p.invoice_id == inv), invoice_total(DS, inv))


class IntegrityRuleTests(unittest.TestCase):
    """Each corruption must be reported by validate()."""

    def assertRejected(self, ds, pattern):
        errors = validate(ds)
        self.assertTrue(any(re.search(pattern, e) for e in errors), errors)

    def test_duplicate_primary_key(self):
        self.assertRejected(mutate("asset", extra=[DS.asset[0]]), "duplicate primary key")

    def test_composite_primary_key(self):
        self.assertRejected(mutate("document_status", extra=[DS.document_status[0]]), "duplicate primary key")

    def test_dangling_foreign_key(self):
        self.assertRejected(mutate("case", asset_id="SYN-A-999"), "no such asset")

    def test_amount_must_be_int_cents(self):
        self.assertRejected(mutate("invoice_line", amount_cents=250.0), "int cents")
        self.assertRejected(mutate("invoice_line", amount_cents=True), "int cents")
        self.assertRejected(mutate("invoice_line", amount_cents=-1), "negative")

    def test_identifier_must_be_synthetic(self):
        self.assertRejected(mutate("vendor", vendor_id="V-1"), "must start with SYN-")

    def test_no_dates_after_cut_off(self):
        self.assertRejected(mutate("case", opened_on=fx.AS_OF + dt.timedelta(days=1)), "after as_of")

    def test_at_most_one_order_per_case(self):
        o = DS.appraisal_order[0]
        self.assertRejected(mutate("appraisal_order", extra=[dc.replace(o, order_id="SYN-O-998")]), "at most one")

    def test_invoice_needs_lines(self):
        inv = DS.invoice[0].invoice_id
        self.assertRejected(drop("invoice_line", lambda l: l.invoice_id == inv), "at least one invoice_line")

    def test_document_rows_match_requirements(self):
        self.assertRejected(drop("document_status", lambda d: d is DS.document_status[0]), "applicable requirements")

    def test_received_on_consistency(self):
        i = next(i for i, d in enumerate(DS.document_status) if d.status is DocumentState.RECEIVED)
        self.assertRejected(mutate("document_status", i, status=DocumentState.MISSING), "received_on")

    def test_case_state_must_match_events(self):
        i = next(i for i, c in enumerate(DS.case) if c.case_id == "SYN-C-005")
        self.assertRejected(mutate("case", i, state=State.CLOSED), "events lead to")

    def test_events_cannot_skip_states(self):
        c = "SYN-C-008"  # pending query, no events
        bad = OperationalEvent("SYN-E-9999", c, fx.AS_OF, State.PENDING_QUERY, State.PENDING_ORDER)
        self.assertRejected(mutate("operational_event", extra=[bad]), "rejected by the state machine")

    def test_closure_needs_validated_report(self):
        oid = next(o.order_id for o in DS.appraisal_order if o.case_id == "SYN-C-001")
        i = next(i for i, r in enumerate(DS.valuation_report) if r.order_id == oid)
        self.assertRejected(mutate("valuation_report", i, systems_updated=False), "systems_updated")

    def test_order_iff_registered(self):
        c = by_id("case", "SYN-C-007")  # pending order: no order allowed
        extra = AppraisalOrder("SYN-O-997", c.case_id, "SYN-V-001", fx.AS_OF, 30000)
        self.assertRejected(mutate("appraisal_order", extra=[extra]), "if and only if")

    def test_order_date_matches_registration_event(self):
        self.assertRejected(mutate("appraisal_order", order_date=DS.appraisal_order[0].order_date - dt.timedelta(days=1)), "order_date")

    def test_payment_needs_approval(self):
        (dup,) = S["duplicate_invoice"]
        extra = PaymentEvent("SYN-P-999", dup, fx.AS_OF, 100)
        self.assertRejected(mutate("payment_event", extra=[extra]), "no approval in force")

    def test_no_overpayment(self):
        p = DS.payment_event[0]
        self.assertRejected(mutate("payment_event", extra=[dc.replace(p, payment_id="SYN-P-998", amount_cents=1)]), "paid .* > invoice total")

    def test_allocation_cannot_exceed_line(self):
        a = DS.cost_allocation[0]
        self.assertRejected(mutate("cost_allocation", amount_cents=a.amount_cents + 1), "allocated")

    def test_rebate_amount_formula(self):
        self.assertRejected(mutate("rebate", amount_cents=DS.rebate[0].amount_cents + 1), "base \\* rate")

    def test_rebate_status_and_date(self):
        i = next(i for i, r in enumerate(DS.rebate) if r.status is RebateStatus.PENDING)
        self.assertRejected(mutate("rebate", i, status=RebateStatus.SETTLED), "settled_on")

    def test_exception_subject_matches_kind(self):
        i = next(i for i, x in enumerate(DS.reconciliation_exception) if x.kind is ExceptionKind.DUPLICATE_INVOICE)
        self.assertRejected(mutate("reconciliation_exception", i, line_id=DS.invoice_line[0].line_id), "needs exactly invoice_id")

    def test_every_record_is_audited(self):
        self.assertRejected(drop("audit_event", lambda a: a.entity == "invoice"), "no create audit event")

    def test_anomalies_are_not_integrity_errors(self):
        """Duplicate numbers and orphan lines are RE-03 findings, not invalid data."""
        self.assertEqual(validate(DS), [])
        self.assertTrue(S["duplicate_invoice"] and S["orphan_invoice"])


class DocumentationTests(unittest.TestCase):
    def test_data_model_documents_every_entity_and_relationship(self):
        for name in ("data-model.md", "data-model.es.md"):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            for entity in ENTITIES:
                self.assertIn(f"`{entity}`", text, (name, entity))
            for rel in RELATIONSHIPS:
                self.assertIn(f"`{rel.child}.{rel.fk}`", text, (name, rel))


if __name__ == "__main__":
    unittest.main()
