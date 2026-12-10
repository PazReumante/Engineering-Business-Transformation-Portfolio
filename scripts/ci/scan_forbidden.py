#!/usr/bin/env python3
"""Scan git-tracked files for forbidden terms and forbidden file types.

Exit 0 = clean, 1 = findings, 2 = usage/config error. Standard library only.
Findings print file:line and the rule, never the matched secret/context body.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / ".github"


def load_rules(path):
    rules = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            rules.append(re.compile(line, re.IGNORECASE))
    return rules


def load_exceptions(path):
    """Exact repo-relative paths exempt from the forbidden-file rules."""
    if not path.exists():
        return frozenset()
    return frozenset(
        line.strip() for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#"))


def parse_private_terms(raw):
    """One literal term per line (case-insensitive). Never logged."""
    return [re.compile(re.escape(t.strip()), re.IGNORECASE)
            for t in (raw or "").splitlines() if t.strip()]


def tracked_files(root):
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True,
                         capture_output=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def scan(root, terms, files_rules, exclude=(), private_terms=(), allowed_paths=()):
    findings = []
    for rel in tracked_files(root):
        if rel in exclude:
            continue
        for rule in files_rules:
            if rel not in allowed_paths and rule.search(rel):
                findings.append((rel, 0, f"forbidden file type: /{rule.pattern}/"))
        path = root / rel
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue  # binary: covered by forbidden-file rules
        for n, line in enumerate(text.splitlines(), 1):
            for rule in terms:
                if rule.search(line):
                    findings.append((rel, n, f"forbidden term: /{rule.pattern}/"))
            for rule in private_terms:
                if rule.search(line):
                    # Never echo the private term, only its location.
                    findings.append((rel, n, "término privado"))
                    break
    return findings


def main():
    try:
        terms = load_rules(CONFIG / "forbidden-terms.txt")
        files_rules = load_rules(CONFIG / "forbidden-files.txt")
        allowed = load_exceptions(CONFIG / "forbidden-files-exceptions.txt")
    except (OSError, re.error) as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 2
    # The rule files themselves legitimately contain the terms.
    exclude = {".github/forbidden-terms.txt", ".github/forbidden-files.txt",
               ".github/forbidden-files-exceptions.txt"}
    raw_private = os.environ.get("FORBIDDEN_TERMS_PRIVATE", "")
    private = parse_private_terms(raw_private)
    if not private:
        print("::warning title=Private term list missing::FORBIDDEN_TERMS_PRIVATE "
              "secret is not set (or is empty); only the public term list was "
              "checked. See .github/CI-README.md.")
    findings = scan(ROOT, terms, files_rules, exclude, private, allowed)
    for rel, n, msg in findings:
        print(f"{rel}:{n}: {msg}")
    print(f"forbidden-terms scan: {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
