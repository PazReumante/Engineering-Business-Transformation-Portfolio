import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
import scan_forbidden  # noqa: E402
import scan_secrets  # noqa: E402


def make_repo(files):
    d = Path(tempfile.mkdtemp())
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    for name, content in files.items():
        p = d / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=d, check=True)
    return d


TERMS = scan_forbidden.load_rules(scan_forbidden.CONFIG / "forbidden-terms.txt")
FILES = scan_forbidden.load_rules(scan_forbidden.CONFIG / "forbidden-files.txt")


class ForbiddenTests(unittest.TestCase):
    def test_clean_repo_passes(self):
        d = make_repo({"a.md": "synthetic data only\n"})
        self.assertEqual(scan_forbidden.scan(d, TERMS, FILES), [])

    def test_forbidden_term_detected(self):
        d = make_repo({"a.md": "line1\nINTERNAL USE " + "ONLY\n"})
        f = scan_forbidden.scan(d, TERMS, FILES)
        self.assertEqual([(x[0], x[1]) for x in f], [("a.md", 2)])

    def test_forbidden_file_type_detected(self):
        d = make_repo({"data/model.xlsx": "x"})
        self.assertEqual(len(scan_forbidden.scan(d, TERMS, FILES)), 1)


SCADA_XLSM = "02-scada-operational-data-processing-toolkit/version-2018-excel-filter/scada-reconstructed-workbook.xlsm"
SCADA_OUTPUTS = {"02-scada-operational-data-processing-toolkit/version-2018-excel-filter/output-2018-exact-marks.xlsx",
                 "02-scada-operational-data-processing-toolkit/version-today-analyzer/output-today-ro-indicators.xlsx"}
CONTROL_DIR = "03-real-estate-operations-optimisation/version-2026-excel-control/"
CONTROL_OUTPUTS = {CONTROL_DIR + p for p in (
    "Control_Operativo_Tasaciones_2026.xlsx",
    "Control_Facturacion_Tasaciones_2026.xlsx",
    "presentations/Control_Operativo_Tasaciones_2026.pptx",
    "presentations/Control_Facturacion_Tasaciones_2026.pptx",
    "manual/Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf",
    "report/Informe_Dashboard_Control_Facturacion_Tasaciones.docx",
)}
KPI_XLSM = "04-business-process-automation/contract-kpi-scorecard/version-2019-excel-dashboard/kpi-scorecard-2019.xlsm"
ALLOWED = scan_forbidden.load_exceptions(scan_forbidden.CONFIG / "forbidden-files-exceptions.txt")


class ExceptionTests(unittest.TestCase):
    def test_exceptions_are_ten_exact_paths(self):
        self.assertEqual(ALLOWED, frozenset({SCADA_XLSM, *SCADA_OUTPUTS, KPI_XLSM, *CONTROL_OUTPUTS}))

    def test_control_workbooks_pass(self):
        d = make_repo({path: "x" for path in CONTROL_OUTPUTS})
        self.assertEqual(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED), [])

    def test_other_workbook_in_control_folder_fails(self):
        for other in (CONTROL_DIR + "other.xlsx",
                      CONTROL_DIR + "presentations/other.pptx",
                      "03-real-estate-operations-optimisation/Control_Operativo_Tasaciones_2026.xlsx",
                      CONTROL_DIR + "Control_Operativo_Tasaciones_2026.xlsm",
                      CONTROL_DIR + "manual/Control_Operativo_Tasaciones_2026.docx"):
            d = make_repo({other: "x"})
            self.assertEqual(len(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED)), 1, other)

    def test_kpi_workbook_passes_only_at_its_path(self):
        d = make_repo({KPI_XLSM: "x"})
        self.assertEqual(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED), [])
        for other in ("04-business-process-automation/contract-kpi-scorecard/version-2019-excel-dashboard/other.xlsm",
                      "04-business-process-automation/contract-kpi-scorecard/kpi-scorecard-2019.xlsm",
                      "04-business-process-automation/contract-kpi-scorecard/version-2019-excel-dashboard/kpi-scorecard-2019.xlsx"):
            d = make_repo({other: "x"})
            self.assertEqual(len(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED)), 1, other)

    def test_output_workbooks_pass(self):
        d = make_repo({path: "x" for path in SCADA_OUTPUTS})
        self.assertEqual(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED), [])

    def test_xlsm_in_allowed_path_passes(self):
        d = make_repo({SCADA_XLSM: "x"})
        self.assertEqual(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED), [])

    def test_xlsm_elsewhere_fails(self):
        for other in ("other/book.xlsm", "02-scada-operational-data-processing-toolkit/book.xlsm",
                      "02-scada-operational-data-processing-toolkit/version-2018-excel-filter/other.xlsm",
                      "02-scada-operational-data-processing-toolkit/excel/scada-reconstructed-workbook.xlsm",
                      "01-engineering-degree-project/excel/scada-reconstructed-workbook.xlsm"):
            d = make_repo({other: "x"})
            self.assertEqual(len(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED)), 1, other)

    def test_xlsx_in_allowed_folder_still_fails(self):
        d = make_repo({"02-scada-operational-data-processing-toolkit/version-2018-excel-filter/x.xlsx": "x"})
        self.assertEqual(len(scan_forbidden.scan(d, TERMS, FILES, allowed_paths=ALLOWED)), 1)


class PrivateTermTests(unittest.TestCase):
    SIM = "zzq-simulated-private-term"

    def test_private_term_detected_without_echo(self):
        d = make_repo({"a.md": "ok\nhello " + self.SIM.upper() + " there\n"})
        priv = scan_forbidden.parse_private_terms("other\n" + self.SIM + "\n")
        f = scan_forbidden.scan(d, TERMS, FILES, private_terms=priv)
        self.assertEqual(f, [("a.md", 2, "término privado")])
        self.assertNotIn(self.SIM, repr(f).lower())

    def test_empty_or_missing_list_finds_nothing(self):
        d = make_repo({"a.md": self.SIM + "\n"})
        for raw in ("", None, "\n  \n"):
            priv = scan_forbidden.parse_private_terms(raw)
            self.assertEqual(priv, [])
            self.assertEqual(scan_forbidden.scan(d, TERMS, FILES, private_terms=priv), [])

    def test_cli_warns_when_secret_missing_and_never_prints_term(self):
        script = Path(scan_forbidden.__file__)
        env = {k: v for k, v in __import__("os").environ.items() if k != "FORBIDDEN_TERMS_PRIVATE"}
        r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, env=env)
        self.assertIn("::warning", r.stdout)
        self.assertEqual(r.returncode, 0, r.stdout)
        env["FORBIDDEN_TERMS_PRIVATE"] = self.SIM
        r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, env=env)
        self.assertNotIn("::warning", r.stdout)
        self.assertNotIn(self.SIM, r.stdout + r.stderr)


class SecretTests(unittest.TestCase):
    def test_secret_detected_and_not_echoed(self):
        fake = "AKIA" + "A" * 16  # synthetic, not a real key
        d = make_repo({"a.txt": f"key={fake}\n"})
        f = scan_secrets.scan(d)
        self.assertEqual(len(f), 1)
        self.assertNotIn(fake, repr(f))

    def test_clean_passes(self):
        d = make_repo({"a.txt": "nothing here\n"})
        self.assertEqual(scan_secrets.scan(d), [])


def commit(d, msg):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                    "commit", "-q", "-m", msg], cwd=d, check=True)


class SecretHistoryTests(unittest.TestCase):
    FAKE = "AKIA" + "B" * 16  # synthetic, not a real key

    def test_deleted_secret_found_in_history_not_in_tree(self):
        d = make_repo({"a.txt": f"key={self.FAKE}\n"})
        commit(d, "add")
        (d / "a.txt").write_text("clean\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=d, check=True)
        commit(d, "remove")
        self.assertEqual(scan_secrets.scan(d), [])
        f, n = scan_secrets.scan_history(d)
        self.assertEqual(n, 2)
        self.assertEqual([(x[1], x[2]) for x in f], [("a.txt", "AWS access key id")])
        self.assertNotIn(self.FAKE, repr(f))

    def test_secret_on_other_branch_found_with_all(self):
        d = make_repo({"a.txt": "clean\n"})
        commit(d, "base")
        subprocess.run(["git", "checkout", "-q", "-b", "side"], cwd=d, check=True)
        (d / "b.txt").write_text(f"{self.FAKE}\n", encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=d, check=True)
        commit(d, "side")
        subprocess.run(["git", "checkout", "-q", "-"], cwd=d, check=True)
        self.assertEqual(len(scan_secrets.scan_history(d)[0]), 1)
        self.assertEqual(scan_secrets.scan_history(d, ["HEAD"])[0], [])

    def test_clean_history_passes(self):
        d = make_repo({"a.txt": "nothing\n"})
        commit(d, "c")
        self.assertEqual(scan_secrets.scan_history(d), ([], 1))


if __name__ == "__main__":
    unittest.main()
