import copy
import re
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
    p = copy.deepcopy(real_doc()["projects"][1])
    p.update({"id": "CAREER", "order": 6, "slug": "06-career-match",
              "title_en": "Career Match"})
    return p


def mutate(idx, **changes):
    doc = real_doc()
    doc["projects"][idx].update(changes)
    return errors_for(doc)


def has(errs, text):
    return any(text in e for e in errs)


class RealRegistryTests(unittest.TestCase):
    def test_committed_registry_is_valid(self):
        self.assertEqual(errors_for(real_doc()), [])

    def test_cli_exit_code_ok(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "registry"
                                                / "validate_projects.py")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_schema_version_is_2(self):
        self.assertEqual(real_doc()["schema_version"], 2)
        doc = real_doc()
        doc["schema_version"] = 1
        self.assertTrue(has(errors_for(doc), "schema_version must be 2"))

    def test_every_entry_has_every_field(self):
        for p in real_doc()["projects"]:
            self.assertEqual(set(p), vp.FIELDS, p["id"])

    def test_unverified_references_are_null(self):
        # Nothing exists yet: no release, commit, demo or published case.
        for p in real_doc()["projects"]:
            for k in ("release_version", "commit_ref", "demo_url",
                      "case_url", "results_evidence_path"):
                self.assertIsNone(p[k], f"{p['id']}.{k}")
            self.assertEqual(p["results"], [], p["id"])


class CountTests(unittest.TestCase):
    def test_four_entries_fail(self):
        doc = real_doc()
        doc["projects"] = doc["projects"][:4]
        self.assertTrue(has(errors_for(doc), "exactly 5 projects, found 4"))

    def test_six_entries_fail(self):
        doc = real_doc()
        doc["projects"].append(extra_project())
        self.assertTrue(has(errors_for(doc), "exactly 5 projects, found 6"))

    def test_five_with_wrong_id_fails(self):
        doc = real_doc()
        doc["projects"][4] = extra_project()
        self.assertTrue(has(errors_for(doc), "ids must be exactly"))

    def test_duplicate_id_fails(self):
        doc = real_doc()
        doc["projects"][4] = copy.deepcopy(doc["projects"][3])
        self.assertTrue(has(errors_for(doc), "ids must be exactly"))


class StatusTests(unittest.TestCase):
    """Section 12: four separate statuses, each mandatory."""

    STATUSES = ("project_status", "demo_status", "publication_status",
                "quality_gate_status")

    def test_four_statuses_are_declared(self):
        self.assertEqual(tuple(vp.STATUS_ENUMS), self.STATUSES)

    def test_absence_of_each_status_fails(self):
        for k in self.STATUSES + ("test_status",):
            with self.subTest(field=k):
                doc = real_doc()
                del doc["projects"][2][k]
                self.assertTrue(has(errors_for(doc),
                                    f"RE: missing field '{k}'"))

    def test_bad_value_of_each_status_fails(self):
        for k in self.STATUSES + ("test_status",):
            with self.subTest(field=k):
                self.assertTrue(has(mutate(2, **{k: "done"}),
                                    f"{k} must be one of"))

    def test_legacy_content_status_is_rejected(self):
        self.assertTrue(has(mutate(0, content_status="in_progress"),
                            "unknown field 'content_status'"))

    def test_statuses_are_independent(self):
        # Demo and QA progress while publication stays unpublished.
        self.assertEqual(mutate(0, demo_status="in_review",
                                quality_gate_status="not_verified"), [])

    def test_ongoing_status_is_kept_for_ai(self):
        ai = [p for p in real_doc()["projects"] if p["id"] == "AI"][0]
        self.assertEqual(ai["project_status"], "ongoing")


class OfficialInventoryTests(unittest.TestCase):
    def test_entries_match_official_table(self):
        for p in real_doc()["projects"]:
            row = vp.OFFICIAL_BY_ID[p["id"]]
            for k in vp.OFFICIAL_CHECKED:
                self.assertEqual(p[k], row[k], f"{p['id']}.{k}")

    def test_mismatch_fails(self):
        for k, bad in (("title_en", "Other"), ("industry", "Other"),
                       ("focus", "Operational Optimisation"),
                       ("project_status", "complete"), ("order", 3)):
            with self.subTest(field=k):
                self.assertTrue(has(mutate(1, **{k: bad}),
                                    f"{k} must match the official"))

    def test_wrong_slug_fails(self):
        self.assertTrue(mutate(1, slug="03-scada"))
        self.assertTrue(mutate(1, slug="02_scada"))


class Section12FieldTests(unittest.TestCase):
    def test_absence_of_each_field_fails(self):
        for k in sorted(vp.FIELDS):
            with self.subTest(field=k):
                doc = real_doc()
                del doc["projects"][1][k]
                self.assertTrue(has(errors_for(doc),
                                    f"missing field '{k}'"))

    def test_unknown_field_fails(self):
        self.assertTrue(has(mutate(0, status="x"), "unknown field 'status'"))

    def test_required_strings_cannot_be_null_or_empty(self):
        for k in ("title_es", "owner", "slug"):
            for bad in (None, "", " "):
                with self.subTest(field=k, value=bad):
                    self.assertTrue(mutate(1, **{k: bad}))

    def test_nullable_strings_accept_null_and_text(self):
        for k in vp.NULLABLE_STR:
            with self.subTest(field=k):
                self.assertEqual(mutate(1, **{k: "Text"}), [])
                self.assertTrue(has(mutate(1, **{k: ""}), f"'{k}' must be"))
                self.assertTrue(has(mutate(1, **{k: 3}), f"'{k}' must be"))

    def test_lists_reject_scalars_and_empty_items(self):
        for k in vp.LISTS:
            with self.subTest(field=k):
                self.assertTrue(has(mutate(1, **{k: None}), f"'{k}' must"))
                self.assertTrue(has(mutate(1, **{k: "x"}), f"'{k}' must"))
                self.assertTrue(has(mutate(1, **{k: [""]}), f"'{k}' must"))

    def test_project_type_enum(self):
        for ok in sorted(vp.NULLABLE_ENUMS["project_type"]) + [None]:
            self.assertEqual(mutate(1, project_type=ok), [], ok)
        self.assertTrue(mutate(1, project_type="hobby"))

    def test_commit_ref_and_release_version_format(self):
        self.assertEqual(mutate(1, commit_ref="0ea84a2"), [])
        self.assertTrue(mutate(1, commit_ref="HEAD"))
        self.assertEqual(mutate(1, release_version="v1.0.0"), [])
        self.assertTrue(mutate(1, release_version="1.0"))

    def test_review_date_format(self):
        self.assertTrue(mutate(1, review_date=None))
        self.assertTrue(mutate(1, review_date="10-12-2026"))

    def test_results_require_evidence_path(self):
        self.assertTrue(has(mutate(1, results=["Observed x"]),
                            "results require results_evidence_path"))

    def test_results_with_existing_evidence_pass(self):
        self.assertEqual(mutate(
            0, results=["Observed x"],
            results_evidence_path="01-engineering-degree-project/README.md"),
            [])


class UrlAndPathTests(unittest.TestCase):
    def test_url_without_matching_status_fails(self):
        self.assertTrue(mutate(1, demo_url="https://example.org/d"))
        self.assertTrue(mutate(1, case_url="https://example.org/c"))

    def test_status_without_url_fails(self):
        self.assertTrue(mutate(1, demo_status="live",
                               quality_gate_status="pass"))
        self.assertTrue(mutate(1, publication_status="published",
                               quality_gate_status="pass"))

    def test_live_requires_quality_gate_pass(self):
        errs = mutate(1, demo_status="live", demo_url="https://example.org/d")
        self.assertTrue(has(errs, "requires quality_gate_status 'pass'"))
        self.assertEqual(mutate(1, demo_status="live",
                                demo_url="https://example.org/d",
                                quality_gate_status="pass"), [])

    def test_published_requires_quality_gate_pass(self):
        errs = mutate(1, publication_status="published",
                      case_url="https://example.org/c",
                      quality_gate_status="not_verified")
        self.assertTrue(has(errs, "requires quality_gate_status 'pass'"))

    def test_non_https_url_fails(self):
        self.assertTrue(mutate(1, demo_status="live",
                               quality_gate_status="pass",
                               demo_url="http://example.org/d"))

    def test_repo_path_must_exist(self):
        empty = Path(tempfile.mkdtemp())
        self.assertTrue(has(errors_for(real_doc(), root=empty),
                            "has no README.md"))

    def test_repo_path_must_equal_slug(self):
        self.assertTrue(mutate(0, repo_path="docs"))

    def test_docs_path_rules(self):
        self.assertTrue(has(mutate(1, docs_path="02-x/docs"),
                            "docs_path must be inside repo_path"))
        self.assertTrue(has(mutate(0, docs_path="01-engineering-degree-"
                                               "project/missing"),
                            "not an existing directory"))
        self.assertTrue(has(mutate(0, docs_path="../etc"),
                            "must be a relative path"))


class SubsetParserTests(unittest.TestCase):
    def test_rejects_unquoted_bool_date_and_float(self):
        for raw in ("yes", "2026-12-10", "1.0"):
            with self.assertRaises(vp.ParseError, msg=raw):
                vp.load_subset(f"projects:\n  - id: {raw}\n")

    def test_rejects_duplicate_key(self):
        with self.assertRaises(vp.ParseError):
            vp.load_subset("projects:\n  - id: A\n    id: B\n")

    def test_rejects_flow_style_tabs_and_comments(self):
        for text in ("projects: [a, b]\n", "projects:\n\t- id: A\n",
                     "projects:\n  - id: A # comment\n",
                     "projects:\n  - id: A\n    l: [a]\n",
                     "projects:\n  - id: A\n    l:\n      - []\n",
                     "projects:\n  - id: A\n    l:\n        - x\n"):
            with self.assertRaises(vp.ParseError, msg=text):
                vp.load_subset(text)

    def test_parses_scalars_and_lists(self):
        doc = vp.load_subset('schema_version: 2\nprojects:\n'
                             '  - id: A\n    t: "x: y"\n    u: null\n'
                             '    e: []\n    l:\n      - a\n      - "b c"\n'
                             '    d: "2026-12-10"\n')
        self.assertEqual(doc, {"schema_version": 2,
                               "projects": [{"id": "A", "t": "x: y",
                                             "u": None, "e": [],
                                             "l": ["a", "b c"],
                                             "d": "2026-12-10"}]})


if __name__ == "__main__":
    unittest.main()


class TypeRobustnessTests(unittest.TestCase):
    """D-16-01 (QA FAIL on FRO-16): '[]' in an enum field raised TypeError
    instead of a schema error. Every value the subset parser can produce
    must give diagnostics, never an exception."""

    ENUM_FIELDS = ("project_status", "demo_status", "publication_status",
                   "quality_gate_status", "test_status", "project_type")
    # Every value type load_subset can return: null, int, str, [], list.
    PARSER_VALUES = (None, 7, "x", [], ["x"])

    def test_empty_list_in_each_enum_field_is_a_schema_error(self):
        for field in self.ENUM_FIELDS:
            with self.subTest(field=field):
                errs = mutate(0, **{field: []})
                self.assertTrue(has(errs, f"{field} must be"), errs)

    def test_any_parser_value_in_any_field_never_raises(self):
        for field in sorted(vp.FIELDS):
            for value in self.PARSER_VALUES:
                with self.subTest(field=field, value=value):
                    errs = mutate(0, **{field: copy.deepcopy(value)})
                    self.assertIsInstance(errs, list)

    def test_cli_reports_list_in_enum_without_traceback(self):
        for field in self.ENUM_FIELDS:
            with self.subTest(field=field):
                text = re.sub(rf"(?m)^    {field}: .*$",
                              f"    {field}: []", REGISTRY_TEXT, count=1)
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "projects.yaml"
                    path.write_text(text, encoding="utf-8")
                    r = subprocess.run(
                        [sys.executable, str(ROOT / "scripts" / "registry"
                                             / "validate_projects.py"),
                         str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertIn(f"{field} must be", r.stdout)
