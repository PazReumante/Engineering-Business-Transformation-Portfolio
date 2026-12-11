#!/usr/bin/env python3
"""Fail if a PR changes project code/data (src/, data/, demo/) without touching docs.

For each top-level project folder with changes under src/, data/ or demo/, at
least one .md file must change in that project or under docs/. The check is
waived when the PR body contains "Documentación: no aplica" followed by a reason.

Usage: check_docs_impact.py [base_ref]   (PR body read from env PR_BODY)
"""
import os
import re
import subprocess
import sys

CODE_DIRS = {"src", "data", "demo"}
WAIVER = re.compile(r"documentaci[oó]n:\s*no aplica\b[\s:.\-–—]*(\S[^\n]*)", re.I)


def has_waiver(body):
    """Waiver needs a non-empty reason after the phrase (template comments ignored)."""
    body = re.sub(r"<!--.*?-->", "", body or "", flags=re.S)
    m = WAIVER.search(body)
    return bool(m and re.search(r"\w", m.group(1)))


def check(files, body=""):
    projects = set()
    docs_touched = set()
    for f in files:
        parts = f.split("/")
        if f.endswith(".md"):
            docs_touched.add(parts[0])
        # project code: <project>/.../(src|data|demo)/...
        if len(parts) > 2 and parts[0] != "docs" and CODE_DIRS & set(parts[1:-1]):
            projects.add(parts[0])
    if has_waiver(body):
        return []
    has_root_docs = "docs" in docs_touched
    return [f"D1 {p}/: cambia src/data/demo sin tocar ningún .md del proyecto ni de docs/ "
            f'(o declara "Documentación: no aplica" con motivo en el PR)'
            for p in sorted(projects) if p not in docs_touched and not has_root_docs]


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "origin/main"
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"],
                         capture_output=True, text=True, check=True).stdout
    failures = check([l for l in out.splitlines() if l], os.environ.get("PR_BODY", ""))
    for f in failures:
        print(f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
