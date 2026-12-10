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

    def test_private_term_detected_and_not_echoed(self):
        # Simulated private list: a fictitious name, never a real one.
        env = {"FORBIDDEN_TERMS_PRIVATE": "# c\n\\bAcmeFicticia\\b\n"}
        private = scan_forbidden.load_private_rules(env)
        d = make_repo({"a.md": "ok\nsocio AcmeFicticia aqui\n"})
        f = scan_forbidden.scan(d, TERMS + private, FILES, private=private)
        self.assertEqual([(x[0], x[1]) for x in f], [("a.md", 2)])
        self.assertNotIn("AcmeFicticia", repr(f))

    def test_private_list_absent_is_empty(self):
        self.assertEqual(scan_forbidden.load_private_rules({}), [])

    def test_forbidden_file_type_detected(self):
        d = make_repo({"data/model.xlsx": "x"})
        self.assertEqual(len(scan_forbidden.scan(d, TERMS, FILES)), 1)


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


if __name__ == "__main__":
    unittest.main()
