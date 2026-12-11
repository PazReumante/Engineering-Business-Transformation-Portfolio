"""Tests for RE-03: reconciliation and KPIs (docs/reconciliation.md)."""
import dataclasses
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from re_ops import fixtures  # noqa: E402
from re_ops.kpis import compute_kpis, percentile  # noqa: E402
from re_ops.reconcile import detect, reconcile  # noqa: E402
from re_ops.schema import (  # noqa: E402
    CostAllocation,
    ExceptionKind,
    InvoiceLine,
    RebateStatus,
)

K = ExceptionKind


def base():
    return fixtures.build_dataset()


def kinds(findings):
    return sorted((f.kind.value, f.subject_id) for f in findings)


def line_of(ds, invoice_id):
    return next(l for l in ds.invoice_line if l.invoice_id == invoice_id)


class FixtureGroundTruth(unittest.TestCase):
    """The default dataset holds exactly the three scenario anomalies."""

    def test_detects_exactly_the_scenarios(self):
        ds = base()
        orphan_line = line_of(ds, "SYN-I-005").line_id
        self.assertEqual(
            kinds(detect(ds)),
            sorted([
                (K.DUPLICATE_INVOICE.value, "SYN-I-004"),
                (K.ORPHAN_INVOICE_LINE.value, orphan_line),
                (K.REBATE_PENDING.value, "SYN-RB-002"),
            ]),
        )

    def test_same_result_for_other_seeds(self):
        for seed in (1, 7, 2026):
            ds = fixtures.build_dataset(seed=seed, background_cases=10)
            self.assertEqual(
                sorted(f.kind.value for f in detect(ds)),
                sorted([K.DUPLICATE_INVOICE.value, K.ORPHAN_INVOICE_LINE.value, K.REBATE_PENDING.value]),
                seed,
            )

    def test_recorded_exceptions_match_detection(self):
        report = reconcile(base())
        self.assertEqual(report.new, [])
        self.assertEqual(report.stale, [])
        self.assertEqual(len(report.confirmed), 3)

    def test_deterministic_order(self):
        self.assertEqual(detect(base()), detect(base()))


class Rules(unittest.TestCase):
    def test_order_without_invoice(self):
        ds = base()
        order = next(o for o in ds.appraisal_order if o.case_id == "SYN-C-001")
        ds = dataclasses.replace(
            ds,
            cost_allocation=tuple(a for a in ds.cost_allocation if a.order_id != order.order_id),
            invoice_line=tuple(l for l in ds.invoice_line if l.order_ref != order.order_id),
        )
        self.assertIn((K.ORDER_WITHOUT_INVOICE.value, order.order_id), kinds(detect(ds)))

    def test_order_without_report_is_not_due(self):
        ds = base()
        found = [f for f in detect(ds) if f.kind is K.ORDER_WITHOUT_INVOICE]
        self.assertEqual(found, [])  # in-flight orders have no report yet

    def test_amount_mismatch_reports_the_difference_in_cents(self):
        ds = base()
        line = line_of(ds, "SYN-I-002")
        bad = dataclasses.replace(line, amount_cents=line.amount_cents + 1)
        ds = dataclasses.replace(ds, invoice_line=tuple(bad if l is line else l for l in ds.invoice_line))
        f = [x for x in detect(ds) if x.kind is K.AMOUNT_MISMATCH]
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0].subject_id, line.line_id)
        self.assertEqual(f[0].difference_cents, 1)

    def test_state_out_of_sync_when_billed_before_report(self):
        ds = base()
        order = next(o for o in ds.appraisal_order if o.case_id == "SYN-C-005")  # report in progress
        line = InvoiceLine("SYN-IL-900", "SYN-I-001", 9, order.order_id, "Appraisal fee (synthetic)", order.fee_cents)
        alloc = CostAllocation("SYN-CA-900", line.line_id, order.order_id, order.fee_cents)
        ds = dataclasses.replace(ds, invoice_line=ds.invoice_line + (line,), cost_allocation=ds.cost_allocation + (alloc,))
        self.assertIn((K.STATE_OUT_OF_SYNC.value, order.order_id), kinds(detect(ds)))

    def test_misallocation_when_allocation_disagrees_with_reference(self):
        ds = base()
        alloc = ds.cost_allocation[0]
        other = next(o for o in ds.appraisal_order if o.order_id != alloc.order_id)
        bad = dataclasses.replace(alloc, order_id=other.order_id)
        ds = dataclasses.replace(ds, cost_allocation=(bad,) + ds.cost_allocation[1:])
        self.assertIn((K.MISALLOCATION.value, alloc.line_id), kinds(detect(ds)))

    def test_misallocation_when_paid_line_is_partly_allocated(self):
        ds = base()
        alloc = ds.cost_allocation[0]
        bad = dataclasses.replace(alloc, amount_cents=alloc.amount_cents - 100)
        ds = dataclasses.replace(ds, cost_allocation=(bad,) + ds.cost_allocation[1:])
        f = [x for x in detect(ds) if x.kind is K.MISALLOCATION]
        self.assertEqual([x.subject_id for x in f], [alloc.line_id])
        self.assertEqual(f[0].difference_cents, 100)

    def test_rebate_pending_only_after_period_end(self):
        ds = base()
        rb = next(r for r in ds.rebate if r.status is RebateStatus.PENDING)
        future = dataclasses.replace(rb, period_end=ds.as_of + dt.timedelta(days=1))
        ds = dataclasses.replace(ds, rebate=tuple(future if r is rb else r for r in ds.rebate))
        self.assertNotIn(K.REBATE_PENDING.value, [f.kind.value for f in detect(ds)])

    def test_duplicate_keeps_the_first_invoice(self):
        f = [x for x in detect(base()) if x.kind is K.DUPLICATE_INVOICE]
        self.assertEqual([x.subject_id for x in f], ["SYN-I-004"])
        self.assertIn("SYN-I-002", f[0].detail)

    def test_new_and_stale_against_recorded(self):
        ds = base()
        ds = dataclasses.replace(ds, reconciliation_exception=ds.reconciliation_exception[1:])
        report = reconcile(ds)
        self.assertEqual(len(report.new), 1)
        self.assertEqual(report.stale, [])


class Kpis(unittest.TestCase):
    def test_percentile_nearest_rank(self):
        self.assertEqual(percentile([1, 2, 3, 4], 50), 2)
        self.assertEqual(percentile([1, 2, 3, 4], 90), 4)
        self.assertIsNone(percentile([], 50))
        with self.assertRaises(ValueError):
            percentile([1], 0)

    def test_fixture_kpis(self):
        ds = base()
        k = compute_kpis(ds)
        self.assertEqual(k["cases_total"], len(ds.case))
        self.assertEqual(k["cases_closed"], 4)
        self.assertEqual(k["cases_open"], len(ds.case) - 4)
        self.assertEqual(k["cases_blocked"], 2)
        self.assertEqual(sum(k["backlog_by_state"].values()), k["cases_open"])
        self.assertEqual(k["invoices_by_status"], {"paid": 3, "rejected": 1, "pending_approval": 1, "approved_unpaid": 0})
        self.assertEqual(k["exceptions_open_by_kind"], {"duplicate_invoice": 1, "orphan_invoice_line": 1, "rebate_pending": 1})
        paid_total = sum(p.amount_cents for p in ds.payment_event)
        self.assertEqual(k["reconciled_cents"], paid_total)
        self.assertEqual(k["rebate_pending_cents"], next(r.amount_cents for r in ds.rebate if r.status is RebateStatus.PENDING))
        num, den = k["document_completeness"]
        self.assertLess(num, den)
        self.assertIsInstance(k["cycle_time_days"]["median"], int)

    def test_money_is_int_cents(self):
        k = compute_kpis(base())
        for key in ("reconciled_cents", "unreconciled_cents", "rebate_pending_cents"):
            self.assertIs(type(k[key]), int, key)


if __name__ == "__main__":
    unittest.main()
