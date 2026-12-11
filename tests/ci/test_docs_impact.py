import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
import check_docs_impact as c  # noqa: E402

P = "04-business-process-automation"


class DocsImpactTests(unittest.TestCase):
    def test_code_without_docs_fails(self):
        self.assertEqual(len(c.check([f"{P}/src/a.py"])), 1)

    def test_data_and_demo_without_docs_fail(self):
        self.assertEqual(len(c.check([f"{P}/demo/x.csv", f"{P}/data/y.csv"])), 1)

    def test_project_md_passes(self):
        self.assertEqual(c.check([f"{P}/src/a.py", f"{P}/README.md"]), [])

    def test_root_docs_md_passes(self):
        self.assertEqual(c.check([f"{P}/src/a.py", "docs/guide.md"]), [])

    def test_other_project_md_does_not_count(self):
        files = [f"{P}/src/a.py", "03-real-estate-operations-optimisation/README.md"]
        self.assertEqual(len(c.check(files)), 1)

    def test_non_code_change_passes(self):
        self.assertEqual(c.check([f"{P}/notes.txt", "scripts/ci/x.py"]), [])

    def test_waiver_with_reason_passes(self):
        body = "Documentación: no aplica. Solo corrige un dato sintético."
        self.assertEqual(c.check([f"{P}/src/a.py"], body), [])

    def test_waiver_without_reason_fails(self):
        self.assertEqual(len(c.check([f"{P}/src/a.py"], "Documentación: no aplica")), 1)

    def test_template_comment_is_not_a_waiver(self):
        body = '<!-- escribe exactamente: "Documentación: no aplica" y el motivo -->'
        self.assertEqual(len(c.check([f"{P}/src/a.py"], body)), 1)


if __name__ == "__main__":
    unittest.main()
