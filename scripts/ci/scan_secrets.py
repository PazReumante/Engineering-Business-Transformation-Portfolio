#!/usr/bin/env python3
"""Basic high-confidence secret scan (stdlib only).

Default mode scans git-tracked text files of the working tree.
``--history [REV ...]`` scans every line added in the git history instead
(default revisions: ``--all``, every ref), so a secret that was committed and
later deleted is still found. History findings give the commit SHA and path.

Complements, not replaces, GitHub secret scanning/push protection.
Never prints the matched value.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

PATTERNS = {
    "private key block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY"),
    "AWS access key id": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "GitHub token": re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{50,}\b"),
    "Slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b"),
    "Anthropic/OpenAI-style API key": re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{32,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "hard-coded credential assignment": re.compile(
        r"(?i)\b(?:password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"),
}


def scan(root, exclude=()):
    findings = []
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True,
                         capture_output=True).stdout
    for rel in (p for p in out.decode("utf-8").split("\0") if p):
        if rel in exclude:
            continue
        try:
            text = (root / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for name, rx in PATTERNS.items():
                if rx.search(line):
                    findings.append((rel, n, name))
    return findings


def _match(line):
    return [name for name, rx in PATTERNS.items() if rx.search(line)]


def scan_history(root, revs=("--all",)):
    """Scan lines added by every commit reachable from ``revs``.

    Returns (findings, commits) where findings are (sha, path, pattern name)
    and commits is the number of commits inspected.
    """
    revs = list(revs) or ["--all"]
    # --diff-merges=first-parent also shows lines introduced while resolving
    # a merge; the extra repetition of merged lines is deduplicated per commit.
    cmd = ["git", "log", "-p", "--no-color", "--no-ext-diff", "--unified=0",
           "--diff-merges=first-parent",
           "--format=commit %H", *revs, "--"]
    out = subprocess.run(cmd, cwd=root, check=True, capture_output=True).stdout
    findings, commits, sha, path = [], 0, None, None
    for raw in out.split(b"\n"):
        line = raw.decode("utf-8", errors="replace")
        if line.startswith("commit ") and len(line) == 47:
            sha, path, commits = line[7:], None, commits + 1
        elif line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and path is not None:
            for name in _match(line[1:]):
                findings.append((sha, path, name))
    return sorted(set(findings)), commits


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--history", nargs="*", metavar="REV",
                    help="scan lines added in git history (default: --all)")
    args = ap.parse_args(argv)
    if args.history is not None:
        revs = args.history or ["--all"]
        findings, commits = scan_history(ROOT, revs)
        for sha, rel, name in findings:
            print(f"{sha[:12]}:{rel}: possible secret ({name})")
        print(f"secret history scan ({' '.join(revs)}): {commits} commit(s), "
              f"{len(findings)} finding(s)")
        return 1 if findings else 0
    findings = scan(ROOT)
    for rel, n, name in findings:
        print(f"{rel}:{n}: possible secret ({name})")
    print(f"secret scan: {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
