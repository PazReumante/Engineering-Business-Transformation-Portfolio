"""BPA-02 tests: ETL standardisation, migration reconciliation/idempotence, KPIs.

All data is synthetic and generated at test time (no XLSX is committed).
"""
import datetime as dt
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bpa import etl, kpis, migration, synthetic  # noqa: E402
from bpa.xlsx import read_xlsx, write_xlsx  # noqa: E402

CONTRACTS = migration.CONTRACTS
HAS_PRIORITY = {"C-01", "C-02", "C-07"}
AS_OF_OPEN = dt.date(2026, 4, 30)    # 60-day window still open for March invoices
AS_OF_FINAL = dt.date(2026, 6, 1)


def dump(conn):
    return {t: conn.execute(f"SELECT * FROM {t} ORDER BY 1,2,3").fetchall()
            for t in ("tickets", "invoices", "rejects")}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        synthetic.write_sources(self.tmp.name)
        self.conn = migration.connect()
        self.addCleanup(self.conn.close)
        self.reports = migration.migrate(self.conn, self.tmp.name)


class TestEtl(Base):
    def test_seven_contracts_seven_schemas(self):
        specs = migration.TICKET_SPECS
        self.assertEqual([s.contract_id for s in specs], list(CONTRACTS))
        self.assertGreaterEqual(len({tuple(sorted(s.columns.values())) for s in specs}), 7)
        self.assertEqual({s.fmt for s in migration.ALL_SPECS}, {"csv", "xlsx"})
        self.assertEqual({s.delimiter for s in specs if s.fmt == "csv"}, {",", ";", "|"})

    def test_same_instant_in_every_encoding(self):
        # T1 opens 2026-03-02 08:00 local (UTC-3) whatever the source encoding
        for c in CONTRACTS:
            row = self.conn.execute(
                "SELECT opened_at FROM tickets WHERE contract_id=? AND ticket_id='T1'", (c,)
            ).fetchone()
            self.assertEqual(row[0], "2026-03-02T08:00:00", c)

    def test_pause_units_and_net_time(self):
        # T3: 3 h paused, expressed in hours ('.' or ',') or minutes depending on source
        for c in CONTRACTS:
            self.assertEqual(self.conn.execute(
                "SELECT paused_min FROM tickets WHERE contract_id=? AND ticket_id='T3'",
                (c,)).fetchone()[0], 180, c)

    def test_money_is_integer_cents_exact(self):
        for c in CONTRACTS:
            n = int(c[-2:])
            got = dict(self.conn.execute(
                "SELECT invoice_id, amount_cents FROM invoices WHERE contract_id=?", (c,)))
            self.assertEqual(got, {"F1": (1000 + 100 * n) * 100, "F2": 125050, "F3": 9999}, c)
            types = {r[0] for r in self.conn.execute(
                "SELECT typeof(amount_cents) FROM invoices WHERE contract_id=?", (c,))}
            self.assertEqual(types, {"integer"})

    def test_sub_cent_amount_rejected_not_rounded(self):
        for c in CONTRACTS:
            row = self.conn.execute(
                "SELECT reason, amount_cents FROM rejects WHERE contract_id=? AND entity='invoice' "
                "AND reason='AMOUNT_PRECISION'", (c,)).fetchall()
            self.assertEqual(row, [("AMOUNT_PRECISION", None)], c)

    def test_xlsx_roundtrip(self):
        p = Path(self.tmp.name) / "rt.xlsx"
        write_xlsx(p, "S", [["a", "b"], ["x & <y>", 1.5], [None, "z"]])
        self.assertEqual(read_xlsx(p, "S"), [["a", "b"], ["x & <y>", "1.5"], ["", "z"]])

    def test_missing_column_fails_loudly(self):
        spec = migration.TICKET_SPECS[0]
        (Path(self.tmp.name) / spec.filename).write_text("a,b\n1,2\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            etl.extract(spec, self.tmp.name)


class TestMigration(Base):
    def test_reconciliation_rows_and_cents(self):
        for r in self.reports:
            self.assertTrue(r.reconciled, (r.contract_id, r.entity))
            self.assertEqual(r.read, r.loaded + r.duplicates + r.rejected)
        for r in (x for x in self.reports if x.entity == "invoice"):
            n = int(r.contract_id[-2:])
            self.assertEqual(r.read, 6)
            self.assertEqual((r.loaded, r.duplicates, r.rejected), (3, 1, 2))
            self.assertEqual(r.cents_loaded, (1000 + 100 * n) * 100 + 125050 + 9999)
            self.assertEqual(r.cents_duplicates, (1000 + 100 * n) * 100)
            self.assertEqual(r.cents_rejected, 500)       # F6 only; F5 amount unparseable
            self.assertEqual(r.unparsed_amount_rows, 1)   # F5
            self.assertEqual(r.dest_cents, r.cents_loaded)

    def test_explicit_dedup_and_conflict(self):
        by = {(r.contract_id, r.entity): r for r in self.reports}
        for c in CONTRACTS:
            self.assertEqual(by[(c, "ticket")].duplicates, 1)       # T1 repeated
        c3 = by[("C-03", "ticket")]
        self.assertEqual(c3.reject_reasons, {"CLOSED_BEFORE_OPENED": 1, "KEY_CONFLICT": 2})
        n = self.conn.execute(
            "SELECT COUNT(*) FROM tickets WHERE contract_id='C-03' AND ticket_id='K1'").fetchone()
        self.assertEqual(n[0], 0)   # neither conflicting copy is loaded

    def test_idempotent_rerun(self):
        before = dump(self.conn)
        kpis_before = kpis.compute(self.conn, "2026-03", AS_OF_FINAL)
        again = migration.migrate(self.conn, self.tmp.name)
        self.assertEqual(dump(self.conn), before)
        for r in again:
            self.assertEqual((r.inserted, r.updated, r.removed), (0, 0, 0), r.contract_id)
            self.assertEqual(r.unchanged, r.loaded)
            self.assertTrue(r.reconciled)
        self.assertEqual(kpis.compute(self.conn, "2026-03", AS_OF_FINAL), kpis_before)

    def test_redelivery_updates_and_removes(self):
        spec = migration.INVOICE_SPECS[0]
        path = Path(self.tmp.name) / spec.filename
        path.write_text("inv_id,period_end,issued,total,amended\n"
                        "F1,2026-02-28,2026-03-04,1.00,N\n"
                        "F9,2026-02-28,2026-03-05,2.00,N\n", encoding="utf-8")
        rep = migration.migrate_source(self.conn, spec, self.tmp.name)
        self.assertEqual((rep.inserted, rep.updated, rep.unchanged, rep.removed), (1, 1, 0, 2))
        self.assertTrue(rep.reconciled)
        self.assertEqual(self.conn.execute(
            "SELECT SUM(amount_cents) FROM invoices WHERE contract_id='C-01'").fetchone()[0], 300)
        self.assertEqual(self.conn.execute(
            "SELECT COUNT(*) FROM rejects WHERE contract_id='C-01' AND entity='invoice'"
        ).fetchone()[0], 0)   # stale rejects are replaced, not accumulated

    def test_mapping_version_recorded(self):
        v = {r[0] for r in self.conn.execute("SELECT mapping_version FROM tickets")}
        self.assertEqual(v, {migration.MAPPING_VERSION})

    def test_reject_reasons_cover_all_bad_rows(self):
        n = self.conn.execute("SELECT COUNT(*) FROM rejects").fetchone()[0]
        self.assertEqual(n, sum(r.rejected for r in self.reports))


class TestKpis(Base):
    def expected(self, c):
        n, s = int(c[-2:]), kpis.SLA_HOURS[c]
        nets = [60 * s - 60, 60 * s + 60, 60 * (s - 1)] + [120] * n
        mttr = [m for i, m in enumerate(nets) if not (i == 2 and c in HAS_PRIORITY)]
        return n, s, nets, mttr

    def test_kpi01_per_contract(self):
        res = kpis.compute(self.conn, "2026-03", AS_OF_FINAL)
        for c in CONTRACTS:
            n, s, nets, _ = self.expected(c)
            k = res[("KPI-01", c)]
            self.assertEqual((k.numerator, k.denominator), (2 + n, 3 + n), c)
            self.assertEqual(k.value, Fraction(2 + n, 3 + n) * 100)
            self.assertTrue(all((m <= 60 * s) == (i != 1) for i, m in enumerate(nets[:3])))

    def test_kpi01_portfolio_is_weighted_not_averaged(self):
        res = kpis.compute(self.conn, "2026-03", AS_OF_FINAL)
        p = res[("KPI-01", "PORTFOLIO")]
        self.assertEqual((p.numerator, p.denominator), (42, 49))
        self.assertEqual(p.present(), "85.7")
        naive = sum(res[("KPI-01", c)].value for c in CONTRACTS) / 7
        self.assertNotEqual(p.value, naive)

    def test_kpi03_mttr_excludes_consulta(self):
        res = kpis.compute(self.conn, "2026-03", AS_OF_FINAL)
        for c in CONTRACTS:
            _, _, _, mttr = self.expected(c)
            k = res[("KPI-03", c)]
            self.assertEqual((k.numerator, k.denominator), (sum(mttr), len(mttr)), c)
            self.assertEqual(k.value, Fraction(sum(mttr), len(mttr) * 60))
        p = res[("KPI-03", "PORTFOLIO")]
        tot = sum(sum(self.expected(c)[3]) for c in CONTRACTS)
        cnt = sum(len(self.expected(c)[3]) for c in CONTRACTS)
        self.assertEqual((p.numerator, p.denominator), (tot, cnt))

    def test_kpi07_and_provisional(self):
        open_ = kpis.compute(self.conn, "2026-03", AS_OF_OPEN)
        final = kpis.compute(self.conn, "2026-03", AS_OF_FINAL)
        for c in CONTRACTS:
            n = int(c[-2:])
            k = final[("KPI-07", c)]
            self.assertEqual((k.numerator, k.denominator), (1 + (n % 2), 3), c)
            self.assertEqual(k.status, "OK")
            self.assertEqual(open_[("KPI-07", c)].status, "PROVISIONAL")
        p = final[("KPI-07", "PORTFOLIO")]
        self.assertEqual((p.numerator, p.denominator), (11, 21))
        self.assertEqual(open_[("KPI-07", "PORTFOLIO")].status, "PROVISIONAL")

    def test_kpi08_business_days(self):
        res = kpis.compute(self.conn, "2026-03", AS_OF_FINAL)
        for c in CONTRACTS:
            k = res[("KPI-08", c)]
            self.assertEqual((k.numerator, k.denominator), (3 + 7 + 9, 3), c)
        self.assertEqual(res[("KPI-08", "PORTFOLIO")].value, Fraction(133, 21))
        self.assertEqual(kpis.business_days_between(dt.date(2026, 2, 28), dt.date(2026, 3, 4)), 3)

    def test_na_when_no_denominator(self):
        res = kpis.compute(self.conn, "2026-01", AS_OF_FINAL)
        k = res[("KPI-01", "C-01")]
        self.assertEqual((k.status, k.value, k.present()), ("N/A", None, "N/A"))
        self.assertEqual(res[("KPI-01", "PORTFOLIO")].status, "N/A")

    def test_other_month_uses_closing_date(self):
        res = kpis.compute(self.conn, "2026-04", AS_OF_FINAL)
        for c in CONTRACTS:
            k = res[("KPI-01", c)]
            self.assertEqual((k.numerator, k.denominator), (1, 1), c)   # only T8

    def test_unconfigured_contract_is_config_faltante(self):
        self.conn.execute(
            "INSERT INTO tickets VALUES ('C-99','Z1','2026-03-02T08:00:00','2026-03-02T09:00:00',"
            "0,'closed','normal','map-v1')")
        res = kpis.compute(self.conn, "2026-03", AS_OF_FINAL)
        k = res[("KPI-01", "C-99")]
        self.assertEqual((k.status, k.value), ("CONFIG_FALTANTE", None))
        self.assertEqual(res[("KPI-01", "PORTFOLIO")].denominator, 49)  # excluded from aggregate


if __name__ == "__main__":
    unittest.main()
