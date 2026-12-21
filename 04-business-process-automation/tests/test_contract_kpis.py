"""BPA-04 tests: OSHA extract, agency figures, validation, long table, 2019 workbook and dashboard.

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
    def test_eleven_kpis_with_unique_codes(self):
        codes = [k.code for k in catalogue.KPIS]
        self.assertEqual(len(codes), 11)
        self.assertEqual(len(set(codes)), 11)
        self.assertEqual(catalogue.BY_CODE["K07"].threshold, 90.0)

    def test_where_each_kpi_takes_its_figures_from(self):
        status = {k.code: k.data_status for k in catalogue.KPIS}
        self.assertEqual([c for c, s in status.items() if s == catalogue.PUBLIC], ["K08", "K10", "K11"])
        self.assertEqual([c for c, s in status.items() if s == catalogue.AGENCY], ["K01", "K02", "K03"])
        self.assertEqual([c for c, s in status.items() if s == catalogue.NONE],
                         ["K04", "K05", "K06", "K07", "K09"])
        self.assertEqual(catalogue.BY_CODE["K10"].unit_en(), "per million hours")
        self.assertEqual(catalogue.BY_CODE["K01"].unit_en(), "%")

    def test_every_goal_has_a_source_and_a_test_but_k03(self):
        for k in catalogue.KPIS:
            self.assertTrue(k.source_es and k.source_en, k.code)
            self.assertIn(k.op, catalogue.OPS, k.code)
            self.assertEqual(k.threshold is None, k.code == "K03", k.code)
        self.assertNotIn("definir", " ".join(k.goal_es for k in catalogue.KPIS))

    def test_meets(self):
        k02, k10, k04 = (catalogue.BY_CODE[c] for c in ("K02", "K10", "K04"))
        self.assertTrue(k02.meets(100.0))
        self.assertFalse(k02.meets(100.1))
        self.assertTrue(k10.meets(8.6))
        self.assertFalse(k10.meets(8.7))
        self.assertFalse(k04.meets(90.0))
        with self.assertRaises(ValueError):
            catalogue.BY_CODE["K03"].meets(10.0)

    def test_safety_goals_are_the_sector_rates(self):
        s = sources.read_sector(SECTOR)
        self.assertEqual((s.establishments, s.hours, s.dafw_cases, s.dafw_days),
                         (101, 32732273, 281, 14365))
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

    def test_one_row_per_contract_and_kpi_k01_to_k09(self):
        self.assertEqual(len(self.entries), 63)
        self.assertEqual(agencies.validate(self.entries), [])
        self.assertEqual(agencies.CODES, ("K01", "K02", "K03", "K04", "K05", "K06", "K07", "K08", "K09"))

    def test_every_row_has_a_source_or_a_reason(self):
        for e in self.entries:
            self.assertTrue(e.note_es and e.note_en, (e.contract, e.kpi))
            self.assertEqual(e.has_figure, e.kpi in ("K01", "K02", "K03", "K08") and bool(e.source_es))
        internal = {e.kpi for e in self.entries if e.reason == "operator_internal"}
        self.assertEqual(internal, {"K04", "K05", "K06", "K07", "K09"})

    def test_a_and_e_share_one_agency(self):
        by = {(e.contract, e.kpi): e for e in self.entries}
        for code in ("K01", "K02", "K03"):
            a, e = by[("A", code)], by[("E", code)]
            self.assertEqual((a.numerator, a.denominator, a.reason), (e.numerator, e.denominator, e.reason))
        self.assertEqual(agencies.AGENCIES["A"], agencies.AGENCIES["E"])
        self.assertEqual(set(agencies.AGENCIES), set(sources.CONTRACTS))

    def test_every_plant_had_no_permit_violation_in_2019(self):
        k08 = [e for e in self.entries if e.kpi == "K08"]
        self.assertEqual(len(k08), 7)
        self.assertTrue(all((e.numerator, e.denominator) == (12, 12) for e in k08))
        self.assertTrue(all("NACWA" in e.source_es for e in k08))

    def test_validation_reports_every_problem(self):
        good = list(self.entries)
        first = good[0]
        broken = [agencies.Entry("A", "K01", 5, None, "x", "x"),
                  agencies.Entry("A", "K02", 5, 0, "x", "x"),
                  agencies.Entry("A", "K03", 5, 5, "", "", "operator_internal"),
                  agencies.Entry("A", "K04", None, None, "x", "x", "operator_internal"),
                  agencies.Entry("A", "K05", None, None, "", "", "made_up"),
                  agencies.Entry("Z", "K10", None, None, "", "", "operator_internal")] + good[5:]
        issues = agencies.validate(broken)
        self.assertIn("contract A K01: numerator and denominator go together", issues)
        self.assertIn("contract A K02: denominator must be positive", issues)
        self.assertIn("contract A K03: a figure needs its source and no reason", issues)
        self.assertIn("contract A K04: a row without figures needs a known reason and no source", issues)
        self.assertIn("contract A K05: a row without figures needs a known reason and no source", issues)
        self.assertIn("contract Z K10: not a contract and KPI of this case", issues)
        self.assertEqual(agencies.validate(good + [first]), ["contract A K01: expected 1 row, found 2"])

    def test_read_checks_columns_and_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.csv"
            path.write_text("contract,kpi\nA,K01\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                agencies.read(path)
            lines = agencies.FILE.read_text(encoding="utf-8").splitlines()
            path.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                agencies.read(path)

    def test_figures_cover_every_kpi_of_every_contract(self):
        figures = agencies.figures(sources.read_selected(EXTRACT), self.entries)
        self.assertEqual(list(figures), list(sources.CONTRACTS))
        for letter, by_code in figures.items():
            self.assertEqual(list(by_code), [k.code for k in catalogue.KPIS])
        self.assertEqual((figures["A"]["K10"].numerator, figures["A"]["K10"].denominator), (17, 1130150))
        self.assertIn("300468", figures["A"]["K11"].source_es)


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.plants = sources.read_selected(EXTRACT)
        self.rows = pipeline.build(self.plants)

    def test_one_row_per_contract_and_kpi(self):
        self.assertEqual(len(self.rows), 77)
        empty = [r for r in self.rows if r.value is None]
        self.assertEqual(len(empty), 47)
        self.assertTrue(all(r.numerator is None and r.source and r.source_es for r in empty))
        self.assertTrue(all(r.data_status == catalogue.NONE for r in empty))
        self.assertTrue(all(r.source and r.source_es for r in self.rows))

    def test_rates_by_hand(self):
        value = {(r.contract, r.kpi): r.value for r in self.rows}
        self.assertEqual(value[("A", "K10")], 15.0)    # 17 x 1e6 / 1,130,150
        self.assertEqual(value[("A", "K11")], 519.4)   # 587 x 1e6 / 1,130,150
        self.assertEqual(value[("D", "K11")], 1235.3)  # 612 x 1e6 / 495,438
        self.assertEqual(value[("A", "K01")], 105.9)   # MWRD revenue 372,556 / 351,918 (USD thousands)
        self.assertEqual(value[("A", "K02")], 87.3)    # MWRD spending 357,486 / 409,380
        self.assertEqual(value[("C", "K02")], 77.6)    # LACSD wastewater spending 526 / 678 (USD million)
        self.assertEqual(value[("B", "K03")], 47.7)    # OCSD 151,904,202 / 318,490,532
        self.assertEqual(value[("G", "K03")], 2.4)     # UOSA 710,758 / 30,236,345
        self.assertEqual(value[("D", "K08")], 100.0)   # NACWA Platinum: 12 of 12 months

    def test_portfolio_adds_numerators_and_denominators(self):
        totals = {r.kpi: r for r in pipeline.portfolio(self.rows)}
        self.assertEqual(set(totals), {"K08", "K10", "K11"})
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
        self.assertEqual(len(rows), 77)
        self.assertEqual(rows[0]["value"], "105.9")
        self.assertEqual(rows[3]["value"], "")
        self.assertEqual(rows[3]["source_es"], agencies.REASONS["operator_internal"][0])
        self.assertEqual(rows[9]["value"], "15.0")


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
        self.assertEqual(dash["C11"].value, "='Contrato A'!$G$17")
        self.assertEqual(dash["C10"].value, "='Contrato A'!$D$4")
        self.assertIn('"K10"', dash["J11"].value)

    def test_cached_values_match_the_pipeline(self):
        dash = self.values["Dashboard"]
        self.assertEqual([dash.cell(11, c).value for c in range(3, 10)],
                         [15.0, 2.3, 8.6, 22.2, 11.3, 8.0, 3.1])
        self.assertEqual((dash["J11"].value, dash["J12"].value), (10.4, 490.0))
        self.assertEqual([dash.cell(10, c).value for c in range(3, 10)], [0.6, 1, 1, 1 / 3, 0.6, 1, 1])
        self.assertEqual((dash["J10"].value, dash["J13"].value), (10 / 13, "30 de 77"))
        self.assertEqual([dash.cell(13, c).value for c in range(3, 10)], [5, 4, 5, 3, 5, 4, 4])
        f = self.values["Contrato F"]
        self.assertEqual(f["G8"].value, "No publicado")
        self.assertEqual(f["G10"].value, 36.0)
        self.assertEqual(f["G18"].value, 376.4)

    def test_status_follows_each_goal(self):
        a, c = self.values["Contrato A"], self.values["Contrato C"]
        self.assertEqual((a["H17"].value, a["H18"].value), ("No cumple", "No cumple"))
        self.assertEqual((c["G17"].value, c["H17"].value), (8.6, "Cumple"))
        self.assertEqual((a["G8"].value, a["H8"].value), (105.9, "Cumple"))
        self.assertEqual((a["G10"].value, a["H10"].value), ("No publicado", "No publicado"))
        self.assertEqual(c["H10"].value, "Meta no publicada")
        self.assertEqual(a["D4"].value, 0.6)
        self.assertEqual(c["E4"].value, "4 de 4 KPIs con dato y meta cumplen la meta")
        formula = self.wb["Contrato A"]["H17"].value
        self.assertIn("G17<=I17", formula)
        self.assertIn("G11>I11", self.wb["Contrato A"]["H11"].value)
        self.assertEqual(self.wb["Contrato A"]["I17"].value, 8.6)

    def test_summary_matrix_reads_every_contract_sheet(self):
        dash, values = self.wb["Dashboard"], self.values["Dashboard"]
        self.assertEqual([dash.cell(18, c).value for c in range(3, 14)],
                         [k.code for k in catalogue.KPIS])
        self.assertEqual(dash["M26"].value, "='Contrato G'!$G$18")
        self.assertEqual(values["M26"].value, 74.8)
        self.assertEqual((values["C20"].value, values["C21"].value), (105.9, "No publicado"))
        self.assertEqual([values.cell(27, c).value for c in (3, 6, 10, 12)], ["Por agencia", "No publicado", 100, 10.4])
        self.assertEqual((values["L19"].value, values["E19"].value), ("≤ 8,6", "P&L"))
        rules = [r.formula[0] for cf in dash.conditional_formatting for r in cf.rules]
        self.assertIn("'Contrato G'!$H$18=\"Cumple\"", rules)

    def test_contract_sheets_read_the_master_sheet(self):
        ws = self.wb["Contrato B"]
        self.assertEqual(ws["B3"].value, "B")
        self.assertEqual(ws["B4"].value, "ADC B")
        formula = ws["G17"].value
        self.assertTrue(formula.startswith("=IF(COUNTIFS(Maestra!$A$4:$A$80"))
        self.assertEqual(ws["I14"].value, 90.0)
        self.assertTrue(ws.column_dimensions["I"].hidden)

    def test_master_has_every_public_figure_and_says_why_the_rest_is_missing(self):
        ws = self.wb["Maestra"]
        rows = list(ws.iter_rows(min_row=4, values_only=True))
        self.assertEqual(len(rows), 77)
        with_data = [r for r in rows if r[3] is not None]
        self.assertEqual(len(with_data), 30)
        self.assertEqual(sorted({r[1] for r in with_data}), ["K01", "K02", "K03", "K08", "K10", "K11"])
        self.assertEqual(with_data[0][:5], ("A", "K01", "2019", 372556000, 351918000))
        self.assertTrue(all(r[5] for r in rows))
        self.assertEqual(rows[3][5], agencies.REASONS["operator_internal"][0])

    def test_no_empty_cell_in_any_kpi_table(self):
        for letter in "ABCDEFG":
            ws = self.values[f"Contrato {letter}"]
            for row in range(8, 19):
                for col in "ABCDEFGHJ":
                    self.assertNotIn(ws[f"{col}{row}"].value, (None, ""), f"{letter} {col}{row}")
        dash = self.values["Dashboard"]
        for row in range(8, 15):
            for col in range(2, 11):
                self.assertIsNotNone(dash.cell(row, col).value, (row, col))
        for row in range(20, 28):
            for col in range(3, 14):
                self.assertIsNotNone(dash.cell(row, col).value, (row, col))

    def test_contract_sheets_show_the_source_or_the_reason(self):
        a = self.wb["Contrato A"]
        self.assertTrue(a["J8"].value.startswith("=LOOKUP(2,1/((Maestra!$A$4:$A$80=$B$3)*"))
        values = self.values["Contrato A"]
        self.assertIn("MWRD", values["J8"].value)
        self.assertEqual(values["J10"].value, agencies.REASONS["no_operating_statement"][0])
        self.assertIn("NACWA", values["J15"].value)
        self.assertIn("300468", values["J17"].value)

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
        self.assertIn("not published", page)
        self.assertIn("by agency", page)
        self.assertIn("title='Operator&#x27;s internal record", page)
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
