"""BPA-04 tests: OSHA extract, NACWA figures, validation, long table, 2019 workbook and dashboard.

The figures checked by hand come from the committed data files
(contract-kpi-scorecard/data/osha_300a_2019_selected.csv and agencies_2019.csv).
"""
import csv
import io
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import olefile  # noqa: E402
from openpyxl import load_workbook  # noqa: E402

from contract_kpis import __main__ as cli  # noqa: E402
from contract_kpis import agencies, catalogue, dashboard, pipeline, sources, vba_build, workbook_2019  # noqa: E402
from bpa.extract import EXCLUDED_ESTABLISHMENTS  # noqa: E402

CASE = Path(__file__).resolve().parents[1] / "contract-kpi-scorecard"
EXTRACT = CASE / "data" / "osha_300a_2019_selected.csv"
SECTOR = CASE / "data" / "osha_300a_2019_sector.csv"


def raw_row(establishment_id, **extra):
    row = {c: "" for c in sources.COLUMNS}
    row.update(establishment_id=f"{establishment_id}.00", establishment_name="Plant",
               company_name="Owner", city="City", state="ST", zip_code="00000",
               naics_code="221320.00", year_filing_for="2019.00",
               annual_average_employees="10.00", total_hours_worked="100000.00",
               total_deaths="0.00", total_dafw_cases="1", total_djtr_cases="0.00",
               total_other_cases="0.00", total_dafw_days="5.00", id="1", ein="")
    row.update(extra)
    return row


class TestCatalogue(unittest.TestCase):
    def test_four_kpis_with_the_original_codes(self):
        codes = [k.code for k in catalogue.KPIS]
        self.assertEqual(codes, ["K08", "K09", "K10", "K11"])
        self.assertEqual(catalogue.BY_CODE["K09"].threshold, 100.0)

    def test_where_each_kpi_takes_its_figures_from(self):
        status = {k.code: k.data_status for k in catalogue.KPIS}
        self.assertEqual([c for c, s in status.items() if s == catalogue.PUBLIC], ["K08", "K09", "K10", "K11"])
        self.assertEqual([c for c, s in status.items() if s == catalogue.NONE], [])
        self.assertEqual(catalogue.BY_CODE["K10"].unit_en(), "per million hours")
        self.assertEqual(catalogue.BY_CODE["K08"].unit_en(), "%")

    def test_every_goal_has_a_source_and_a_test(self):
        for k in catalogue.KPIS:
            self.assertTrue(k.source_es and k.source_en, k.code)
            self.assertIn(k.op, catalogue.OPS, k.code)
            self.assertIsNotNone(k.threshold, k.code)
        self.assertNotIn("definir", " ".join(k.goal_es for k in catalogue.KPIS))

    def test_meets(self):
        k08, k10 = (catalogue.BY_CODE[c] for c in ("K08", "K10"))
        self.assertTrue(k08.meets(100.0))
        self.assertFalse(k08.meets(99.9))
        self.assertTrue(k10.meets(8.6))
        self.assertFalse(k10.meets(8.7))

    def test_safety_goals_are_the_sector_rates(self):
        s = sources.read_sector(SECTOR)
        self.assertEqual((s.establishments, s.hours, s.dafw_cases, s.dafw_days),
                         (100, 32593896, 280, 14185))
        self.assertEqual(round(s.dafw_cases * 1e6 / s.hours, 1), catalogue.BY_CODE["K10"].threshold)
        self.assertEqual(round(s.dafw_days * 1e6 / s.hours, 1), catalogue.BY_CODE["K11"].threshold)


class TestSources(unittest.TestCase):
    def all_rows(self):
        return [raw_row(i) for i in sources.CONTRACTS.values()] + [raw_row("999")]

    def test_select_keeps_the_seven_plants_in_contract_order(self):
        rows = self.all_rows()[::-1]
        out = sources.select(rows)
        self.assertEqual([r["establishment_id"] for r in out], list(sources.CONTRACTS.values()))
        self.assertEqual(out[0]["total_hours_worked"], "100000")
        self.assertEqual(set(out[0]), set(sources.COLUMNS))

    def test_select_fails_when_a_plant_is_missing_or_repeated(self):
        with self.assertRaises(ValueError):
            sources.select(self.all_rows()[1:])
        with self.assertRaises(ValueError):
            sources.select(self.all_rows() + [raw_row(sources.CONTRACTS["A"])])

    def test_counts_must_be_whole_numbers(self):
        rows = self.all_rows()
        rows[0]["total_dafw_days"] = "2.50"
        with self.assertRaises(ValueError):
            sources.select(rows)

    def test_select_file_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "national.csv", Path(tmp) / "extract.csv"
            rows = self.all_rows()
            rows[0]["city"] = "Peñalolén"
            with open(src, "w", newline="", encoding="latin-1") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            self.assertEqual(sources.select_file(src, dst), 7)
            plants = sources.read_selected(dst)
        self.assertEqual([p.contract for p in plants], list("ABCDEFG"))
        self.assertEqual(plants[0].city, "Peñalolén")

    def test_sector_keeps_wastewater_with_enough_hours(self):
        rows = [raw_row(1), raw_row(2, total_hours_worked="99999.00"),
                raw_row(3, naics_code="221310.00"), raw_row(4, total_dafw_cases="3.00")]
        s = sources.sector(rows)
        self.assertEqual((s.establishments, s.hours, s.dafw_cases, s.dafw_days), (2, 200000, 4, 10))
        with self.assertRaises(ValueError):
            sources.sector([raw_row(3, naics_code="221310.00")])

    def test_sector_leaves_out_the_authors_former_employers(self):
        excluded = sorted(EXCLUDED_ESTABLISHMENTS)[0]
        s = sources.sector([raw_row(1), raw_row(excluded)])
        self.assertEqual((s.establishments, s.hours), (1, 100000))

    def test_sector_file_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "national.csv", Path(tmp) / "sector.csv"
            rows = [raw_row(1), raw_row(2)]
            with open(src, "w", newline="", encoding="latin-1") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            made = sources.sector_file(src, dst)
            self.assertEqual(sources.read_sector(dst), made)
        self.assertEqual(made.establishments, 2)

    def test_committed_extract(self):
        plants = sources.read_selected(EXTRACT)
        a = plants[0]
        self.assertEqual((a.contract, a.establishment_id, a.hours, a.dafw_cases, a.dafw_days),
                         ("A", "300468", 1130150, 17, 587))
        self.assertEqual(len(plants), 7)


class TestAgencies(unittest.TestCase):
    def setUp(self):
        self.entries = agencies.read()

    def test_one_row_per_contract_for_k08_and_k09(self):
        self.assertEqual(len(self.entries), 14)
        self.assertEqual(agencies.validate(self.entries), [])
        self.assertEqual(agencies.CODES, ("K08", "K09"))

    def test_every_row_has_a_figure_and_its_source(self):
        for e in self.entries:
            self.assertTrue(e.has_figure and e.source_es and e.source_en, (e.contract, e.kpi))
            self.assertEqual(e.reason, "")

    def test_findings_closure_from_osha_inspections(self):
        k09 = {e.contract: e for e in self.entries if e.kpi == "K09"}
        self.assertEqual({x: (e.numerator, e.denominator) for x, e in k09.items()},
                         {"A": (0, 0), "B": (1, 1), "C": (2, 2), "D": (3, 3), "E": (2, 2),
                          "F": (0, 0), "G": (0, 0)})
        self.assertEqual([x for x, e in k09.items() if e.no_findings], ["A", "F", "G"])
        self.assertTrue(all(e.source_es.startswith("OSHA, inspecciones") for e in k09.values()))
        self.assertIn("1344292.015", k09["B"].source_es)
        self.assertIn("0 de 0", k09["F"].source_es)

    def test_every_plant_had_no_permit_violation_in_2019(self):
        k08 = [e for e in self.entries if e.kpi == "K08"]
        self.assertEqual(len(k08), 7)
        self.assertTrue(all((e.numerator, e.denominator) == (12, 12) for e in k08))
        self.assertTrue(all("NACWA" in e.source_es for e in k08))

    def test_validation_reports_every_problem(self):
        good = list(self.entries)
        first = good[0]
        pending = "osha_inspections_pending"
        broken = [agencies.Entry("A", "K08", 5, None, "x", "x"),
                  agencies.Entry("A", "K09", 5, 0, "x", "x"),
                  agencies.Entry("E", "K09", 3, 2, "x", "x"),
                  agencies.Entry("F", "K08", 0, 0, "x", "x"),
                  agencies.Entry("B", "K08", 5, 5, "", "", pending),
                  agencies.Entry("B", "K09", None, None, "x", "x", pending),
                  agencies.Entry("C", "K09", None, None, "", "", "made_up"),
                  agencies.Entry("Z", "K10", None, None, "", "", pending)] + good[4:5] + good[6:8] + good[9:10] + good[12:]
        issues = agencies.validate(broken)
        self.assertIn("contract A K08: numerator and denominator go together", issues)
        self.assertIn("contract A K09: denominator must be positive, or 0 of 0", issues)
        self.assertIn("contract E K09: more closed than issued", issues)
        self.assertIn("contract F K08: denominator must be positive", issues)
        self.assertIn("contract B K08: a figure needs its source and no reason", issues)
        self.assertIn("contract B K09: a row without figures needs a known reason and no source", issues)
        self.assertIn("contract C K09: a row without figures needs a known reason and no source", issues)
        self.assertIn("contract Z K10: not a contract and KPI of this case", issues)
        self.assertEqual(agencies.validate(good + [first]), ["contract A K08: expected 1 row, found 2"])

    def test_read_checks_columns_and_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.csv"
            path.write_text("contract,kpi\nA,K08\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                agencies.read(path)
            lines = agencies.FILE.read_text(encoding="utf-8").splitlines()
            path.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                agencies.read(path)

    def test_figures_cover_every_kpi_of_every_contract(self):
        figures = agencies.figures(sources.read_selected(EXTRACT), self.entries)
        self.assertEqual(list(figures), list(sources.CONTRACTS))
        for by_code in figures.values():
            self.assertEqual(list(by_code), [k.code for k in catalogue.KPIS])
        self.assertEqual((figures["A"]["K10"].numerator, figures["A"]["K10"].denominator), (17, 1130150))
        self.assertIn("300468", figures["A"]["K11"].source_es)


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.plants = sources.read_selected(EXTRACT)
        self.rows = pipeline.build(self.plants)

    def test_one_row_per_contract_and_kpi(self):
        self.assertEqual(len(self.rows), 28)
        empty = [r for r in self.rows if r.value is None]
        self.assertEqual([(r.contract, r.kpi) for r in empty], [(x, "K09") for x in "AFG"])
        self.assertTrue(all((r.numerator, r.denominator) == (0, 0) for r in empty))
        self.assertTrue(all("0 of 0" in r.source and "0 de 0" in r.source_es for r in empty))
        self.assertTrue(all(r.data_status == catalogue.PUBLIC for r in self.rows))
        self.assertTrue(all(r.source and r.source_es for r in self.rows))

    def test_rates_by_hand(self):
        value = {(r.contract, r.kpi): r.value for r in self.rows}
        self.assertEqual(value[("A", "K10")], 15.0)    # 17 x 1e6 / 1,130,150
        self.assertEqual(value[("A", "K11")], 519.4)   # 587 x 1e6 / 1,130,150
        self.assertEqual(value[("D", "K11")], 1235.3)  # 612 x 1e6 / 495,438
        self.assertEqual(value[("D", "K08")], 100.0)   # NACWA Platinum: 12 of 12 months

    def test_portfolio_adds_numerators_and_denominators(self):
        totals = {r.kpi: r for r in pipeline.portfolio(self.rows)}
        self.assertEqual(set(totals), {"K08", "K09", "K10", "K11"})
        self.assertEqual((totals["K09"].numerator, totals["K09"].denominator, totals["K09"].value), (8, 8, 100.0))
        self.assertEqual((totals["K08"].numerator, totals["K08"].denominator, totals["K08"].value), (84, 84, 100.0))
        self.assertEqual((totals["K10"].numerator, totals["K10"].denominator), (45, 4336782))
        self.assertEqual(totals["K10"].value, 10.4)  # 45 x 1e6 / 4,336,782
        mean = sum(r.value for r in self.rows if r.kpi == "K10") / 7
        self.assertNotAlmostEqual(totals["K10"].value, round(mean, 1))

    def test_validation_reports_every_problem(self):
        good = list(self.plants)
        self.assertEqual(pipeline.validate(good), [])
        p = good[0]
        broken = [sources.Plant("A", p.establishment_id, p.name, p.city, p.state, 0, 3, 2),
                  sources.Plant("Z", "1", "x", "x", "x", 10, -1, 0)] + good[1:]
        issues = pipeline.validate(broken)
        self.assertIn("contract A: hours worked must be positive", issues)
        self.assertIn("contract A: fewer days away than cases with days away", issues)
        self.assertIn("contract Z: not in the contract list", issues)
        self.assertIn("contract Z: negative count", issues)
        self.assertEqual(pipeline.validate(good + [p]), ["contract A: expected 1 plant, found 2"])
        with self.assertRaises(ValueError):
            pipeline.build(broken)

    def test_write_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "long.csv"
            pipeline.write_csv(self.rows, path)
            with open(path, encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 28)
        self.assertEqual(rows[0]["value"], "100.0")
        self.assertEqual((rows[1]["numerator"], rows[1]["denominator"], rows[1]["value"]), ("0", "0", ""))
        self.assertIn("1403210.015", rows[1]["source_es"])
        self.assertEqual(rows[2]["value"], "15.0")


class TestWorkbook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "book.xlsm"
        workbook_2019.build(sources.read_selected(EXTRACT), cls.path)
        cls.wb = load_workbook(cls.path, keep_vba=True)
        cls.values = load_workbook(cls.path, data_only=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_sheets(self):
        self.assertEqual(self.wb.sheetnames, workbook_2019.SHEETS)
        names = ["Dashboard"] + [f"Contrato {x}" for x in "ABCDEFG"] + ["Maestra", "KPIs",
                                                                         "Fuentes"]
        self.assertEqual(self.wb.sheetnames, names)

    def test_is_a_macro_workbook(self):
        with zipfile.ZipFile(self.path) as z:
            self.assertIn("xl/vbaProject.bin", z.namelist())
            types = z.read("[Content_Types].xml").decode()
        self.assertIn("application/vnd.ms-excel.sheet.macroEnabled.main+xml", types)

    def test_dashboard_links_to_each_contract_and_back(self):
        dash = self.wb["Dashboard"]
        targets = [dash.cell(14, c).hyperlink.location for c in range(3, 10)]
        self.assertEqual(targets, [f"'Contrato {x}'!A1" for x in "ABCDEFG"])
        matrix = [dash.cell(r, 2).hyperlink.location for r in range(20, 27)]
        self.assertEqual(matrix, targets)
        self.assertEqual(self.wb["Contrato C"]["H1"].hyperlink.location, "'Dashboard'!A1")
        self.assertEqual(dash["C11"].value, "='Contrato A'!$G$10")
        self.assertEqual(dash["C10"].value, "='Contrato A'!$D$4")
        self.assertIn('"K10"', dash["J11"].value)

    def test_cached_values_match_the_pipeline(self):
        dash = self.values["Dashboard"]
        self.assertEqual([dash.cell(11, c).value for c in range(3, 10)],
                         [15.0, 2.3, 8.6, 22.2, 11.3, 8.0, 3.1])
        self.assertEqual((dash["J11"].value, dash["J12"].value), (10.4, 490.0))
        self.assertEqual([dash.cell(10, c).value for c in range(3, 10)], [1 / 3, 1, 1, 0.5, 0.5, 1, 1])
        self.assertEqual((dash["J10"].value, dash["J13"].value), (19 / 25, "28 de 28"))
        self.assertEqual([dash.cell(13, c).value for c in range(3, 10)], [4] * 7)
        self.assertEqual(dash["B13"].value, "KPIs con dato (de 4)")
        f = self.values["Contrato F"]
        self.assertEqual((f["G8"].value, f["G9"].value), (100.0, agencies.NO_FINDINGS[0]))
        self.assertEqual(f["G11"].value, 376.4)

    def test_status_follows_each_goal(self):
        a, c = self.values["Contrato A"], self.values["Contrato C"]
        self.assertEqual((a["H10"].value, a["H11"].value), ("No cumple", "No cumple"))
        self.assertEqual((c["G10"].value, c["H10"].value), (8.6, "Cumple"))
        self.assertEqual((a["G8"].value, a["H8"].value), (100.0, "Cumple"))
        self.assertEqual((a["G9"].value, a["H9"].value), (agencies.NO_FINDINGS[0], "Sin hallazgos"))
        self.assertEqual((c["G9"].value, c["H9"].value), (100.0, "Cumple"))
        self.assertEqual(a["D4"].value, 1 / 3)
        self.assertEqual(a["E4"].value, "1 de 3 KPIs evaluados cumplen la meta")
        self.assertEqual(c["E4"].value, "4 de 4 KPIs evaluados cumplen la meta")
        self.assertIn("G10<=I10", self.wb["Contrato A"]["H10"].value)
        self.assertIn("G8>=I8", self.wb["Contrato A"]["H8"].value)
        self.assertEqual(self.wb["Contrato A"]["I10"].value, 8.6)

    def test_summary_matrix_reads_every_contract_sheet(self):
        dash, values = self.wb["Dashboard"], self.values["Dashboard"]
        self.assertEqual([dash.cell(18, c).value for c in range(3, 7)], [k.code for k in catalogue.KPIS])
        self.assertEqual(dash["F26"].value, "='Contrato G'!$G$11")
        self.assertEqual(values["F26"].value, 74.8)
        self.assertEqual((values["C20"].value, values["D20"].value), (100.0, agencies.NO_FINDINGS[0]))
        self.assertEqual(values["D21"].value, 100.0)
        self.assertEqual([values.cell(27, c).value for c in range(3, 7)], [100.0, 100.0, 10.4, 490.0])
        self.assertEqual((values["C19"].value, values["E19"].value), ("≥ 100 %", "≤ 8,6"))
        rules = [r.formula[0] for cf in dash.conditional_formatting for r in cf.rules]
        self.assertIn("'Contrato G'!$H$11=\"Cumple\"", rules)

    def test_contract_sheets_read_the_master_sheet(self):
        ws = self.wb["Contrato B"]
        self.assertEqual(ws["B3"].value, "B")
        self.assertEqual(ws["B4"].value, "ADC B")
        self.assertTrue(ws["G10"].value.startswith("=IF(COUNTIFS(Maestra!$A$4:$A$31"))
        self.assertEqual(ws["I9"].value, 100.0)
        self.assertTrue(ws.column_dimensions["I"].hidden)

    def test_master_has_every_figure_with_its_source(self):
        ws = self.wb["Maestra"]
        rows = list(ws.iter_rows(min_row=4, values_only=True))
        self.assertEqual(len(rows), 28)
        self.assertTrue(all(r[3] is not None and r[4] is not None and r[5] for r in rows))
        self.assertEqual(rows[0][:5], ("A", "K08", "2019", 12, 12))
        self.assertEqual(rows[1][:5], ("A", "K09", "2019", 0, 0))

    def test_no_empty_cell_in_any_kpi_table(self):
        for letter in "ABCDEFG":
            ws = self.values[f"Contrato {letter}"]
            for row in range(8, 12):
                for col in "ABCDEFGHJ":
                    self.assertNotIn(ws[f"{col}{row}"].value, (None, ""), f"{letter} {col}{row}")
        dash = self.values["Dashboard"]
        for row in range(8, 15):
            for col in range(2, 11):
                self.assertIsNotNone(dash.cell(row, col).value, (row, col))
        for row in range(20, 28):
            for col in range(3, 7):
                self.assertIsNotNone(dash.cell(row, col).value, (row, col))

    def test_contract_sheets_show_the_source_or_the_reason(self):
        a = self.wb["Contrato A"]
        self.assertTrue(a["J8"].value.startswith("=LOOKUP(2,1/((Maestra!$A$4:$A$31=$B$3)*"))
        values = self.values["Contrato A"]
        self.assertIn("NACWA", values["J8"].value)
        self.assertIn("1403210.015", values["J9"].value)
        self.assertIn("300468", values["J10"].value)

    def test_catalogue_explains_the_kpis_left_out(self):
        ws = self.values["KPIs"]
        self.assertEqual(ws["A1"].value, "Los 4 KPIs del caso")
        self.assertIn("11 KPIs", ws["A2"].value)
        self.assertEqual([ws.cell(r, 1).value for r in range(4, 8)], ["K08", "K09", "K10", "K11"])

    def test_no_plant_names_on_contract_sheets(self):
        names = [p.name for p in sources.read_selected(EXTRACT)]
        for letter in "ABCDEFG":
            text = " ".join(str(c) for row in self.wb[f"Contrato {letter}"]
                            .iter_rows(values_only=True) for c in row if c is not None)
            self.assertFalse(any(n in text for n in names))

    def test_same_input_gives_the_same_file(self):
        again = Path(self.tmp.name) / "again.xlsm"
        workbook_2019.build(sources.read_selected(EXTRACT), again)
        self.assertEqual(again.read_bytes(), self.path.read_bytes())

    def test_committed_workbook_is_up_to_date(self):
        # Compare the parts, not the zip bytes, which depend on the zlib version.
        committed = CASE / "version-2019-excel-dashboard" / "kpi-scorecard-2019.xlsm"
        with zipfile.ZipFile(committed) as a, zipfile.ZipFile(self.path) as b:
            self.assertEqual(a.namelist(), b.namelist())
            for name in a.namelist():
                self.assertEqual(a.read(name), b.read(name), name)


VBA = CASE / "version-2019-excel-dashboard" / "vba"


def bas(name):
    return (VBA / f"{name}.bas").read_text(encoding="utf-8")


class TestMacros(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "book.xlsm"
        workbook_2019.build(sources.read_selected(EXTRACT), cls.path)
        with zipfile.ZipFile(cls.path) as z:
            cls.bin = z.read("xl/vbaProject.bin")
            cls.drawings = " ".join(z.read(n).decode() for n in z.namelist() if n.endswith(".vml"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_project_holds_the_modules(self):
        ole = olefile.OleFileIO(io.BytesIO(self.bin))
        for name in workbook_2019.MODULES:
            code = vba_build.decompress(ole.openstream(f"VBA/{name}").read()).decode("cp1252")
            self.assertEqual(code.replace("\r\n", "\n"), bas(name))
        streams = {"/".join(p) for p in ole.listdir()}
        for sheet in workbook_2019.SHEETS:
            self.assertIn(f"VBA/{workbook_2019.code_name(sheet)}", streams)
        self.assertIn("VBA/ThisWorkbook", streams)

    def test_every_button_runs_a_public_macro(self):
        public = set(re.findall(r"^Public Sub (\w+)\(\)", bas("KpiNav") + bas("KpiCarga"), re.M))
        used = {m for buttons in workbook_2019.BUTTONS.values() for _, _, m in buttons}
        self.assertEqual(used, public)
        for macro in used:
            self.assertIn(macro, self.drawings)

    def test_module_rules(self):
        for name in workbook_2019.MODULES:
            code = bas(name)
            self.assertTrue(code.startswith(f'Attribute VB_Name = "{name}"\nOption Explicit\n'))
            code.encode("cp1252")
            for word in ("Declare ", "Shell", "CreateObject", "GetObject", "Kill ", "URLDownload",
                         "Auto_Open", "Workbook_Open", "SendKeys"):
                self.assertNotIn(word, code, f"{name}: {word}")

    def test_navigation_knows_the_contracts(self):
        self.assertIn(f'LETTERS As String = "{"".join(sources.CONTRACTS)}"', bas("KpiNav"))
        self.assertIn('PREFIX As String = "Contrato "', bas("KpiNav"))

    def test_loader_reads_the_long_table_and_the_master_sheet(self):
        code = bas("KpiCarga")
        found = re.findall(r'(c\w+) = FindColumn\(header, "([^"]+)"\)', code)
        self.assertIn(("cSource", "source_es|fuente"), found)   # the Spanish source wins
        aliases = {k: v.split("|") for k, v in found}
        self.assertEqual(set(aliases), {"cContract", "cKpi", "cPeriod", "cNum", "cDen", "cSource"})
        english = {a[0] for a in aliases.values()}
        self.assertTrue(english <= set(pipeline.FIELDS))
        every = {name for _, names in found for name in names.split("|")}
        master_header = [c.value for c in load_workbook(self.path)["Maestra"][3]]
        self.assertTrue({h.lower() for h in master_header[:6]} <= every)
        self.assertIn(f'STATUS_CELL As String = "{workbook_2019.STATUS_CELL}"', code)
        self.assertIn(f"FIRST_ROW As Long = {workbook_2019.MASTER_FIRST_ROW}", code)

    def test_compression_round_trip(self):
        for data in (b"", b"abc" * 3000, bytes(range(256)) * 40, bas("KpiCarga").encode("cp1252")):
            self.assertEqual(vba_build.decompress(vba_build.compress(data)), data)
        with self.assertRaises(ValueError):
            vba_build.decompress(b"\x00")

    def test_encryption_round_trip(self):
        for value in (b"\x00", b"\xff\xff\xff\xff", b"x" * 30):
            hexstr = vba_build._encrypt(value, vba_build.PROJECT_ID, 7)
            self.assertEqual(vba_build._decrypt(hexstr), value)


class TestDashboard(unittest.TestCase):
    def setUp(self):
        self.rows = pipeline.build(sources.read_selected(EXTRACT))
        self.totals = pipeline.portfolio(self.rows)

    def test_html(self):
        page = dashboard.html(self.rows, self.totals)
        self.assertEqual(page.count('class="bar"'), 14)
        self.assertIn("Portfolio 10.4", page)
        self.assertIn("Contract D: 1 235.3", page)
        self.assertEqual(page.count("No findings (0 of 0)"), 3)
        self.assertNotIn("not loaded yet", page)
        self.assertNotIn("not published", page)
        self.assertIn("title='OSHA inspections opened 2015 to 2019 at Stickney", page)
        self.assertNotIn("http", page)

    def test_number_formats(self):
        self.assertEqual(dashboard._fmt(1235.3), "1 235.3")
        self.assertEqual(dashboard._fmt_es(1235.3), "1.235,3")

    def test_pngs(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.png", Path(tmp) / "b.png"
            dashboard.png(self.rows, self.totals, a)
            dashboard.workbook_png(self.rows, self.totals, b)
            for path in (a, b):
                self.assertEqual(path.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


class TestCli(unittest.TestCase):
    def test_builds_both_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            case = Path(tmp)
            for sub in ("data", "version-2019-excel-dashboard", "version-today-pipeline"):
                (case / sub).mkdir()
            national = case / "national.csv"
            with open(EXTRACT, encoding="utf-8") as f, \
                    open(national, "w", newline="", encoding="latin-1") as g:
                g.write(f.read())
            self.assertEqual(cli.main(["--select", str(national)], case=case), 0)
            made = sorted(p.name for p in case.rglob("*") if p.is_file())
        self.assertEqual(made, ["dashboard-2019.png", "dashboard-today.png", "dashboard.html",
                                "kpi-scorecard-2019.xlsm", "kpi_long.csv", "national.csv",
                                "osha_300a_2019_sector.csv", "osha_300a_2019_selected.csv"])


if __name__ == "__main__":
    unittest.main()
