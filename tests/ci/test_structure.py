import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
import check_structure  # noqa: E402

TEMPLATE = [f"{check_structure.TEMPLATE_DIR}/{f}" for f in check_structure.TEMPLATE_FILES]


class StructureTests(unittest.TestCase):
    def test_clean_tree_passes(self):
        files = TEMPLATE + ["README.md", "01-demo-case/README.md",
                            "01-demo-case/docs/a.md"]
        self.assertEqual(check_structure.check(files), [])

    def test_placeholder_only_folder_fails(self):
        files = TEMPLATE + ["01-demo-case/README.md",
                            "01-demo-case/assets/.gitkeep"]
        f = check_structure.check(files)
        self.assertEqual(f, ["S1 empty folder (placeholders only): 01-demo-case/assets/"])

    def test_project_without_readme_fails(self):
        files = TEMPLATE + ["02-other-case/docs/a.md"]
        self.assertEqual(check_structure.check(files),
                         ["S2 project folder without README.md: 02-other-case/"])

    def test_non_project_folder_needs_no_readme(self):
        self.assertEqual(check_structure.check(TEMPLATE + ["scripts/x.py"]), [])

    def test_missing_template_file_fails(self):
        f = check_structure.check(TEMPLATE[1:])
        self.assertEqual(f, [f"S3 template file missing: {TEMPLATE[0]}"])

    def test_current_repository_passes(self):
        root = Path(__file__).resolve().parents[2]
        self.assertEqual(check_structure.check(check_structure.tracked_files(root)), [])


if __name__ == "__main__":
    unittest.main()
