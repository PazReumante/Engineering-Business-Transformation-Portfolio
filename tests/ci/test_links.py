import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
import check_links  # noqa: E402


def make(files):
    d = tempfile.mkdtemp()
    for rel, text in files.items():
        p = Path(d, rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return d, sorted(files)


class SlugTests(unittest.TestCase):
    def test_github_rules(self):
        self.assertEqual(check_links.slugify("What exists today"), "what-exists-today")
        self.assertEqual(check_links.slugify("Code and data"), "code-and-data")
        self.assertEqual(check_links.slugify("Código y datos"), "código-y-datos")
        self.assertEqual(check_links.slugify("1. Intro: `api` (v2)!"), "1-intro-api-v2")


class LinkTests(unittest.TestCase):
    def test_clean_repo_has_no_findings(self):
        d, files = make({
            "README.md": "[a](docs/a.md) [b](docs/a.md#second-part) [c](#top) [x](https://example.com/nope)\n# Top\n",
            "docs/a.md": "# A\n## Second part\n[up](../README.md) [dir](../docs/)\n",
        })
        self.assertEqual(check_links.check(d, files), [])

    def test_missing_file_is_reported(self):
        d, files = make({"README.md": "see [x](docs/missing.md)\n"})
        f = check_links.check(d, files)
        self.assertEqual([(x[0], x[1], x[3]) for x in f],
                         [("README.md", 1, "target is not a tracked file or folder")])

    def test_missing_anchor_is_reported(self):
        d, files = make({"README.md": "[x](a.md#nope)\n", "a.md": "# Yes\n"})
        self.assertEqual(check_links.check(d, files)[0][3], "anchor not found in target")

    def test_duplicate_headings_get_suffix(self):
        d, files = make({"README.md": "[x](#notes-1)\n## Notes\n## Notes\n"})
        self.assertEqual(check_links.check(d, files), [])

    def test_links_in_code_are_ignored(self):
        d, files = make({"README.md": "```\n[x](missing.md)\n```\nuse `[y](missing.md)`\n"})
        self.assertEqual(check_links.check(d, files), [])

    def test_path_outside_repo_is_reported(self):
        d, files = make({"README.md": "[x](../outside.md)\n"})
        self.assertEqual(check_links.check(d, files)[0][3], "points outside the repository")


if __name__ == "__main__":
    unittest.main()
