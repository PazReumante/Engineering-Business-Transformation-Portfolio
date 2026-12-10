import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "registry"))
import validate_projects as vp  # noqa: E402

REGISTRY_TEXT = (ROOT / "projects.yaml").read_text(encoding="utf-8")


def real_doc():
    return vp.load_subset(REGISTRY_TEXT)


def errors_for(doc, root=ROOT):
    return vp.validate(doc, root=root)


def extra_project():
    return {"id": "CAREER", "order": 6, "slug": "06-career-match",
            "title": "x", "industry": "x", "focus": "x",
            "content_status": "planned", "demo_status": "not_started",
            "publication_status": "unpublished", "repo_path": None,
            "case_url": None, "demo_url": None}


class RealRegistryTests(unittest.TestCase):
    def test_committed_registry_is_valid(self):
        self.assertEqual(errors_for(real_doc()), [])

    def test_cli_exit_code_ok(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "registry"
                                                / "validate_projects.py")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class CountTests(unittest.TestCase):
    def test_four_entries_fail(self):
        doc = real_doc()
        doc["projects"] = doc["projects"][:4]
        errs = errors_for(doc)
        self.assertTrue(any("exactly 5 projects, found 4" in e for e in errs),
                        errs)

    def test_six_entries_fail(self):
        doc = real_doc()
        doc["projects"].append(extra_project())
        errs = errors_for(doc)
        self.assertTrue(any("exactly 5 projects, found 6" in e for e in errs),
                        errs)

    def test_five_with_wrong_id_fails(self):
        doc = real_doc()
        doc["projects"][4] = extra_project()
        self.assertTrue(any("ids must be exactly" in e
                            for e in errors_for(doc)))

    def test_duplicate_id_fails(self):
        doc = real_doc()
        doc["projects"][4] = copy.deepcopy(doc["projects"][3])
        self.assertTrue(any("ids must be exactly" in e
                            for e in errors_for(doc)))


class FieldTests(unittest.TestCase):
    def mutate(self, idx, **changes):
        doc = real_doc()
        doc["projects"][idx].update(changes)
        return errors_for(doc)

    def test_unknown_and_missing_fields_fail(self):
        doc = real_doc()
        doc["projects"][0]["status"] = "in_progress"
        del doc["projects"][1]["demo_status"]
        errs = errors_for(doc)
        self.assertTrue(any("unknown field 'status'" in e for e in errs))
        self.assertTrue(any("missing field 'demo_status'" in e for e in errs))

    def test_bad_enum_fails(self):
        self.assertTrue(self.mutate(1, content_status="done"))

    def test_statuses_are_independent(self):
        # content complete while demo not started and unpublished is valid
        self.assertEqual(self.mutate(1, content_status="complete"), [])

    def test_wrong_order_and_slug_fail(self):
        self.assertTrue(self.mutate(1, order=3))
        self.assertTrue(self.mutate(1, slug="03-scada"))


class UrlTests(unittest.TestCase):
    def mutate(self, idx, **changes):
        doc = real_doc()
        doc["projects"][idx].update(changes)
        return errors_for(doc)

    def test_url_without_matching_status_fails(self):
        self.assertTrue(self.mutate(1, demo_url="https://example.org/d"))
        self.assertTrue(self.mutate(1, case_url="https://example.org/c"))

    def test_status_without_url_fails(self):
        self.assertTrue(self.mutate(1, demo_status="live"))
        self.assertTrue(self.mutate(1, publication_status="published"))

    def test_live_with_https_url_passes(self):
        self.assertEqual(self.mutate(1, demo_status="live",
                                     demo_url="https://example.org/d"), [])

    def test_non_https_url_fails(self):
        self.assertTrue(self.mutate(1, demo_status="live",
                                    demo_url="http://example.org/d"))

    def test_repo_path_must_exist(self):
        empty = Path(tempfile.mkdtemp())
        errs = errors_for(real_doc(), root=empty)
        self.assertTrue(any("has no README.md" in e for e in errs), errs)

    def test_repo_path_must_equal_slug(self):
        self.assertTrue(self.mutate(0, repo_path="docs"))


class SubsetParserTests(unittest.TestCase):
    def test_rejects_unquoted_bool_word(self):
        with self.assertRaises(vp.ParseError):
            vp.load_subset("projects:\n  - id: yes\n")

    def test_rejects_duplicate_key(self):
        with self.assertRaises(vp.ParseError):
            vp.load_subset("projects:\n  - id: A\n    id: B\n")

    def test_rejects_flow_style_and_tabs(self):
        for text in ("projects: [a, b]\n", "projects:\n\t- id: A\n",
                     "projects:\n  - id: A # comment\n"):
            with self.assertRaises(vp.ParseError, msg=text):
                vp.load_subset(text)

    def test_parses_scalars(self):
        doc = vp.load_subset('schema_version: 1\nprojects:\n'
                             '  - id: A\n    t: "x: y"\n    u: null\n')
        self.assertEqual(doc, {"schema_version": 1,
                               "projects": [{"id": "A", "t": "x: y",
                                             "u": None}]})


if __name__ == "__main__":
    unittest.main()
