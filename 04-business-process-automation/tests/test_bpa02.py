"""BPA-02 tests: ETL standardisation, migration reconciliation and idempotence, KPIs.

The pipeline runs on the committed public extracts in data/ (EPA DMR Nevada and
OSHA Form 300A); small inline rows test each rule on its own.
"""
import csv
import datetime as dt
import gzip
import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from bpa import __main__ as cli  # noqa: E402
from bpa import etl, extract, kpis, migration  # noqa: E402
from bpa import sources as S  # noqa: E402

DATA = migration.DATA
EPA_FILE = DATA / migration.SOURCE_FILES["epa_dmr"]
OSHA_FILE = DATA / migration.SOURCE_FILES["osha_300a"]


def raw_rows(path):
    return [r for _, r in etl.read_csv(path)]


def dmr_row(**kw):
    row = {c: "" for c in S.DMR_COLUMNS}
    row.update(EXTERNAL_PERMIT_NMBR="NV0000001", PERM_FEATURE_NMBR="001",
               LIMIT_SET_DESIGNATOR="A", PARAMETER_CODE="00310",
               PARAMETER_DESC="BOD, 5-day, 20 deg. C", MONITORING_LOCATION_CODE="1",
               STATISTICAL_BASE_CODE="MK", LIMIT_VALUE_TYPE_CODE="C3", LIMIT_TYPE_CODE="ENF",
               LIMIT_VALUE_QUALIFIER_CODE="<=", LIMIT_VALUE_STANDARD_UNITS="30",
               STANDARD_UNIT_DESC="mg/L", MONITORING_PERIOD_END_DATE="09/30/2019",
               DMR_VALUE_QUALIFIER_CODE="=", DMR_VALUE_STANDARD_UNITS="12.5",
               VALUE_RECEIVED_DATE="10/28/2019")
    row.update(kw)
    return row


def osha_row(**kw):
    row = {"establishment_id": "100.00", "state": "NV", "naics_code": "221320.00",
           "size": "2.00", "year_filing_for": "2019.00", "annual_average_employees": "50.00",
           "total_hours_worked": "100000.00", "total_deaths": "0.00",
           "total_dafw_cases": "2.00", "total_djtr_cases": "1.00", "total_other_cases": "3.00",
           "total_dafw_days": "40.00"}
    row.update(kw)
    return row


def write_csv(path, rows, gz=False, encoding="utf-8"):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    data = buf.getvalue().encode(encoding)
    if gz:
        with gzip.open(path, "wb") as fh:
            fh.write(data)
    else:
        Path(path).write_bytes(data)


class Pipeline(unittest.TestCase):
    """One load of the committed extracts, shared by the tests that only read it."""

    @classmethod
    def setUpClass(cls):
        cls.conn = migration.connect()
        cls.reports = {r.source: r for r in migration.migrate(cls.conn)}
        cls.kpis = kpis.compute(cls.conn)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def kpi(self, kpi, scope, period):
        found = [k for k in self.kpis if (k.kpi, k.scope, k.period) == (kpi, scope, period)]
        self.assertEqual(len(found), 1, (kpi, scope, period))
        return found[0]


class TestParsing(unittest.TestCase):
    def test_us_dates(self):
        self.assertEqual(etl.parse_date("02/01/2018"), dt.date(2018, 2, 1))
        for text, reason in (("", "MISSING_DATE"), ("2018-02-01", "BAD_DATE")):
            with self.assertRaises(etl.RowError) as ctx:
                etl.parse_date(text)
            self.assertEqual(ctx.exception.reason, reason)

    def test_decimals_kept_exact(self):
        self.assertEqual(etl.parse_decimal(".20000001"), Decimal("0.20000001"))
        self.assertIsNone(etl.parse_decimal(""))
        for bad in ("1,5", "NaN"):
            with self.assertRaises(etl.RowError):
                etl.parse_decimal(bad)

    def test_osha_counts(self):
        self.assertEqual(etl.parse_count("17.00"), 17)
        for text, reason in (("", "MISSING_NUMBER"), ("1.50", "NOT_WHOLE_NUMBER"),
                             ("-1.00", "NEGATIVE_NUMBER")):
            with self.assertRaises(etl.RowError) as ctx:
                etl.parse_count(text)
            self.assertEqual(ctx.exception.reason, reason)

    def test_fiscal_year_starts_in_october(self):
        self.assertEqual(kpis.fiscal_year(dt.date(2018, 9, 30)), "FY2018")
        self.assertEqual(kpis.fiscal_year(dt.date(2018, 10, 31)), "FY2019")


class TestEtlRules(unittest.TestCase):
    def reason(self, source, row):
        records, rejects = etl.standardise(source, [(1, row)])
        self.assertEqual(len(records) + len(rejects), 1)
        return rejects[0].reason if rejects else None

    def test_valid_dmr_row(self):
        records, _ = etl.standardise("epa_dmr", [(1, dmr_row(VIOLATION_CODE="E90",
                                                            DAYS_LATE="3"))])
        (_, rec), = records
        self.assertEqual((rec.limit, rec.value, rec.days_late), (Decimal(30), Decimal("12.5"), 3))
        self.assertEqual(rec.violations, frozenset({"E90"}))
        self.assertEqual(rec.received_on, dt.date(2019, 10, 28))

    def test_dmr_rejects(self):
        cases = {
            "MISSING_KEY": dict(EXTERNAL_PERMIT_NMBR=""),
            "BAD_DATE": dict(MONITORING_PERIOD_END_DATE="2019-09-30"),
            "LIMIT_WITHOUT_OPERATOR": dict(LIMIT_VALUE_QUALIFIER_CODE=""),
            "UNKNOWN_LIMIT_TYPE": dict(LIMIT_TYPE_CODE="XYZ"),
            "UNKNOWN_NODI": dict(DMR_VALUE_STANDARD_UNITS="", NODI_CODE="Z"),
            "VALUE_AND_NODI": dict(NODI_CODE="C"),
            "UNKNOWN_VIOLATION": dict(VIOLATION_CODE="X99"),
            "BAD_DAYS_LATE": dict(DAYS_LATE="-2"),
            "BAD_NUMBER": dict(DMR_VALUE_STANDARD_UNITS="12,5"),
        }
        for reason, change in cases.items():
            self.assertEqual(self.reason("epa_dmr", dmr_row(**change)), reason, reason)

    def test_report_only_value_has_no_limit(self):
        row = dmr_row(LIMIT_VALUE_QUALIFIER_CODE="", LIMIT_VALUE_STANDARD_UNITS="")
        self.assertIsNone(self.reason("epa_dmr", row))

    def test_osha_rejects(self):
        cases = {
            "MISSING_KEY": dict(state=""),
            "UNKNOWN_SIZE": dict(size="21.00"),
            "NO_HOURS": dict(total_hours_worked="0.00"),
            "HOURS_ABOVE_SIZE_LIMIT": dict(size="1.00", total_hours_worked="200000.00"),
            "NOT_WHOLE_NUMBER": dict(total_dafw_days="2.50"),
        }
        for reason, change in cases.items():
            self.assertEqual(self.reason("osha_300a", osha_row(**change)), reason, reason)
        self.assertIsNone(self.reason("osha_300a", osha_row(size="3.00",
                                                             total_hours_worked="9000000.00")))

    def test_missing_column_fails_loudly(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.csv"
            row = osha_row()
            del row["size"]
            write_csv(path, [row])
            conn = migration.connect()
            self.addCleanup(conn.close)
            with self.assertRaisesRegex(ValueError, "missing columns"):
                migration.migrate_source(conn, "osha_300a", path)

    def test_latin1_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.csv"
            path.write_bytes("a,b\nPe\xf1a,1\n".encode("latin-1"))
            self.assertEqual(etl.read_csv(path)[0][1]["a"], "Pe\xf1a")


class TestCommittedExtracts(unittest.TestCase):
    def test_no_identity_columns(self):
        header = next(csv.reader(io.StringIO(OSHA_FILE.read_text(encoding="utf-8"))))
        self.assertEqual(tuple(header), S.OSHA_COLUMNS)
        self.assertFalse(set(header) & set(S.OSHA_DROPPED))

    def test_no_excluded_establishment(self):
        ids = {str(int(float(r["establishment_id"]))) for r in raw_rows(OSHA_FILE)}
        self.assertEqual(len(ids), 867)
        self.assertFalse(ids & extract.EXCLUDED_ESTABLISHMENTS)

    def test_epa_scope(self):
        rows = raw_rows(EPA_FILE)
        self.assertEqual(len(rows), 100185)
        self.assertEqual(len({r["EXTERNAL_PERMIT_NMBR"] for r in rows}), 23)
        self.assertEqual(tuple(rows[0]), S.DMR_COLUMNS)


class TestMigration(Pipeline):
    def test_reconciliation(self):
        epa, osha = self.reports["epa_dmr"], self.reports["osha_300a"]
        self.assertTrue(epa.reconciled and osha.reconciled)
        self.assertEqual((epa.read, epa.loaded, epa.merged, epa.rejected), (100185, 100175, 10, 0))
        self.assertEqual((osha.read, osha.loaded, osha.rejected), (867, 863, 4))
        self.assertEqual(osha.reject_reasons, {"HOURS_ABOVE_SIZE_LIMIT": 4})

    def test_value_with_two_violations_is_merged(self):
        merged = self.conn.execute(
            "SELECT COUNT(*) FROM dmr_values WHERE violations LIKE '%,%'").fetchone()[0]
        self.assertEqual(merged, 10)

    def test_idempotent_rerun(self):
        before = self.conn.execute("SELECT * FROM safety_summaries ORDER BY 1").fetchall()
        rep = migration.migrate_source(self.conn, "osha_300a", OSHA_FILE)
        self.assertEqual((rep.inserted, rep.updated, rep.removed, rep.unchanged),
                         (0, 0, 0, 863))
        self.assertEqual(before, self.conn.execute(
            "SELECT * FROM safety_summaries ORDER BY 1").fetchall())

    def test_mapping_version_recorded(self):
        versions = {r[0] for r in self.conn.execute("SELECT mapping_version FROM dmr_values")}
        self.assertEqual(versions, {migration.MAPPING_VERSION})


class TestRedelivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.conn = migration.connect()
        self.addCleanup(self.conn.close)

    def load(self, rows):
        write_csv(self.dir / "o.csv", rows)
        return migration.migrate_source(self.conn, "osha_300a", self.dir / "o.csv")

    def test_duplicates_conflicts_updates_and_removals(self):
        a, b, c = osha_row(), osha_row(establishment_id="200"), osha_row(establishment_id="300")
        rep = self.load([a, dict(a), b, c, dict(c, total_dafw_days="41.00")])
        self.assertEqual((rep.loaded, rep.duplicates, rep.rejected), (2, 1, 2))
        self.assertEqual(rep.reject_reasons, {"KEY_CONFLICT": 2})
        self.assertTrue(rep.reconciled)
        rep = self.load([dict(a, total_dafw_days="50.00")])
        self.assertEqual((rep.updated, rep.removed, rep.inserted), (1, 1, 0))

    def test_dmr_conflict_beyond_violation(self):
        write_csv(self.dir / "d.csv.gz", [dmr_row(VIOLATION_CODE="D90"),
                                          dmr_row(VIOLATION_CODE="E90"),
                                          dmr_row(PERM_FEATURE_NMBR="002"),
                                          dmr_row(PERM_FEATURE_NMBR="002",
                                                  DMR_VALUE_STANDARD_UNITS="13")], gz=True)
        rep = migration.migrate_source(self.conn, "epa_dmr", self.dir / "d.csv.gz")
        self.assertEqual((rep.loaded, rep.merged, rep.rejected), (1, 1, 2))
        self.assertEqual(self.conn.execute("SELECT violations FROM dmr_values").fetchone()[0],
                         "D90,E90")


class TestKpis(Pipeline):
    def test_kpi01_matches_an_independent_count(self):
        rows = [r for r in raw_rows(EPA_FILE)
                if r["EXTERNAL_PERMIT_NMBR"] == "NV0020150" and r["LIMIT_TYPE_CODE"] == "ENF"
                and r["LIMIT_VALUE_STANDARD_UNITS"] and r["DMR_VALUE_STANDARD_UNITS"]
                and kpis.fiscal_year(etl.parse_date(r["MONITORING_PERIOD_END_DATE"])) == "FY2017"]
        values = {}
        for r in rows:  # one value can come twice, once per violation
            key = tuple(r[c] for c in S.DMR_COLUMNS if c != "VIOLATION_CODE")
            values.setdefault(key, set()).add(r["VIOLATION_CODE"])
        k = self.kpi("KPI-01", "NV0020150", "FY2017")
        self.assertEqual(k.denominator, len(values))
        self.assertEqual(k.numerator, sum(1 for v in values.values() if "E90" not in v))

    def test_portfolio_is_weighted_not_averaged(self):
        plants = [k for k in self.kpis if k.kpi == "KPI-01" and k.scope_type == "plant"
                  and k.period == "FY2017"]
        total = self.kpi("KPI-01", "PORTFOLIO", "FY2017")
        self.assertEqual(total.numerator, sum(k.numerator for k in plants))
        self.assertEqual(total.denominator, sum(k.denominator for k in plants))
        self.assertEqual(total.present(), "97.6")
        mean = sum(k.value for k in plants) / len(plants)
        self.assertNotEqual(round(float(mean), 1), float(total.present()))

    def test_osha_rates(self):
        k = self.kpi("KPI-04", "PORTFOLIO", "2019")
        self.assertEqual((k.numerator, k.denominator), (1487, 134485984))
        self.assertEqual(k.present(), "11.1")
        self.assertEqual(self.kpi("KPI-05", "PORTFOLIO", "2019").present(), "372.7")
        self.assertEqual(self.kpi("KPI-06", "PORTFOLIO", "2019").present(), "25.2")
        naics = [k for k in self.kpis if k.kpi == "KPI-04" and k.scope_type == "naics"]
        self.assertEqual({k.scope for k in naics}, {"221310", "221320"})
        self.assertEqual(sum(k.denominator for k in naics), 134485984)

    def test_no_kpi_without_denominator(self):
        self.assertTrue(all(k.denominator > 0 for k in self.kpis))

    def test_rounding_half_up(self):
        self.assertEqual(kpis.Kpi("KPI-01", "epa_dmr", "plant", "x", "FY", 1, 8).present(), "12.5")
        self.assertEqual(kpis.Kpi("KPI-01", "epa_dmr", "plant", "x", "FY", 1, 16).present(), "6.3")

    def test_limit_check(self):
        self.assertEqual(kpis.limit_check(self.conn),
                         {"agree": 15063, "flag_only": 10, "recomputed_only": 34})


class TestCli(unittest.TestCase):
    def test_run_reproduces_committed_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in migration.SOURCE_FILES.values():
                shutil.copy(DATA / name, tmp)
            with redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["run"], data=Path(tmp)), 0)
            for name in ("load_report.csv", "kpi_values.csv"):
                self.assertEqual((Path(tmp) / name).read_text(encoding="utf-8"),
                                 (DATA / name).read_text(encoding="utf-8"), name)

    def test_extract_command(self):
        with mock.patch.object(extract, "extract_epa", return_value={}) as epa, \
                mock.patch.object(extract, "extract_osha", return_value={}) as osha, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["extract", "--epa-dir", "a", "--osha-csv", "b"],
                                      data=Path("out")), 0)
        epa.assert_called_once()
        osha.assert_called_once()


class TestExtract(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def test_epa_keeps_sanitary_permits_only(self):
        for fy in extract.FISCAL_YEARS:
            rows = [dmr_row(), dmr_row(EXTERNAL_PERMIT_NMBR="NV0000002",
                                       PARAMETER_DESC="Manganese, total recoverable")]
            write_csv(self.dir / f"NV_FY{fy}_NPDES_DMRS.csv", rows)
        out = self.dir / "e.csv.gz"
        self.assertEqual(extract.extract_epa(self.dir, out, check=False),
                         {"rows_read": 14, "permits": 1, "rows_kept": 7})
        with gzip.open(out, "rb") as fh:
            self.assertTrue(fh.read(10).startswith(b"EXTERNAL"))
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            extract.extract_epa(self.dir, out)

    def test_osha_drops_identity_and_excluded(self):
        excluded = next(iter(extract.EXCLUDED_ESTABLISHMENTS))
        extra = {c: "x" for c in S.OSHA_DROPPED}
        rows = [dict(osha_row(), **extra),
                dict(osha_row(establishment_id=f"{excluded}.00"), **extra),
                dict(osha_row(establishment_id="7.00", naics_code="221110.00"), **extra)]
        write_csv(self.dir / "ita.csv", rows)
        out = self.dir / "o.csv"
        self.assertEqual(extract.extract_osha(self.dir / "ita.csv", out, check=False),
                         {"rows_read": 3, "sector_rows": 2, "excluded": 1, "rows_kept": 1})
        self.assertEqual(out.read_text(encoding="utf-8").splitlines()[0],
                         ",".join(S.OSHA_COLUMNS))
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            extract.extract_osha(self.dir / "ita.csv", out)

    def test_osha_latin1(self):
        write_csv(self.dir / "ita.csv", [dict(osha_row(), company_name="Pe\xf1a")],
                  encoding="latin-1")
        res = extract.extract_osha(self.dir / "ita.csv", self.dir / "o.csv", check=False)
        self.assertEqual(res["rows_kept"], 1)


if __name__ == "__main__":
    unittest.main()
