#!/usr/bin/env python3
"""Check repository structure conventions (docs/conventions.md).

Rules:
  S1  No empty folders: every tracked folder holds at least one file that is
      not a placeholder (.gitkeep, .keep, .gitignore alone).
  S2  Every project folder (NN-kebab-case at the root) has a README.md.
  S3  The project template has every mandatory file.

Exit 0 = clean, 1 = findings. Standard library only.
"""
import re
import subprocess
import sys
from pathlib import PurePosixPath

PLACEHOLDERS = {".gitkeep", ".keep", ".gitignore"}
PROJECT_DIR = re.compile(r"^\d{2}-[a-z0-9]+(-[a-z0-9]+)*$")
TEMPLATE_DIR = "docs/templates/project"
TEMPLATE_FILES = (
    "README.md",
    "assets/README.md",
    "docs/01-executive-summary.md",
    "docs/02-business-context.md",
    "docs/03-problem-statement.md",
    "docs/04-requirements.md",
    "docs/05-methodology.md",
    "docs/06-system-architecture.md",
    "docs/07-data-architecture.md",
    "docs/08-implementation.md",
    "docs/09-validation-and-testing.md",
    "docs/10-business-impact.md",
    "docs/11-live-demo.md",
    "docs/12-lessons-learned.md",
)


def tracked_files(root):
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True,
                         capture_output=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def check(files):
    findings = []
    real = {}  # folder -> has a non-placeholder file somewhere below it
    for rel in files:
        path = PurePosixPath(rel)
        is_real = path.name not in PLACEHOLDERS
        for parent in path.parents:
            key = str(parent)
            if key == ".":
                continue
            real[key] = real.get(key, False) or is_real
    for folder in sorted(f for f, ok in real.items() if not ok):
        findings.append(f"S1 empty folder (placeholders only): {folder}/")

    present = set(files)
    for folder in sorted({PurePosixPath(f).parts[0] for f in files
                          if len(PurePosixPath(f).parts) > 1}):
        if PROJECT_DIR.match(folder) and f"{folder}/README.md" not in present:
            findings.append(f"S2 project folder without README.md: {folder}/")

    for name in TEMPLATE_FILES:
        if f"{TEMPLATE_DIR}/{name}" not in present:
            findings.append(f"S3 template file missing: {TEMPLATE_DIR}/{name}")
    return findings


def main():
    findings = check(tracked_files("."))
    for line in findings:
        print(line)
    if findings:
        print(f"{len(findings)} structure finding(s). See docs/conventions.md.")
        return 1
    print("structure: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
