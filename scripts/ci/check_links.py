#!/usr/bin/env python3
"""Check internal links in tracked Markdown files.

Rules:
  L1  A relative link must point to a tracked file or folder.
  L2  A link with an anchor (#section) must point to a heading that exists
      in the target Markdown file, using GitHub's anchor rules.

Not checked: external links (http, https, mailto), because their result
depends on the network and on third-party sites; links inside code blocks
and inline code.

Exit 0 = clean, 1 = findings. Standard library only.
"""
import re
import subprocess
import sys
import unicodedata
from pathlib import PurePosixPath
from urllib.parse import unquote

LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
HTML_ANCHOR = re.compile(r"<a\s+[^>]*(?:name|id)=\"([^\"]+)\"", re.IGNORECASE)
FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")
EXTERNAL = ("http://", "https://", "mailto:", "ftp://", "tel:")


def tracked_files(root):
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, check=True,
                         capture_output=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def slugify(text):
    """GitHub-style anchor for a heading text."""
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = text.replace("`", "")
    text = unicodedata.normalize("NFC", text).strip().lower()
    out = []
    for ch in text:
        cat = unicodedata.category(ch)
        if ch in (" ", "-"):
            out.append("-" if ch == " " else ch)
        elif ch == "_" or cat[0] in ("L", "N") or cat == "Mn":
            out.append(ch)
    return "".join(out)


def strip_code(lines):
    """Yield (line_number, text) with fenced and inline code removed."""
    in_fence = False
    for n, line in enumerate(lines, 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        yield n, INLINE_CODE.sub("", line)


def anchors_of(text):
    seen = {}
    anchors = set()
    for _, line in strip_code(text.splitlines()):
        m = HEADING.match(line)
        if m:
            base = slugify(m.group(2))
            count = seen.get(base, 0)
            anchors.add(base if count == 0 else f"{base}-{count}")
            seen[base] = count + 1
        for a in HTML_ANCHOR.findall(line):
            anchors.add(a)
    return anchors


def check(root, files=None):
    root = PurePosixPath(root)
    files = files if files is not None else tracked_files(str(root))
    tracked = set(files)
    folders = {str(PurePosixPath(f).parent) for f in files}
    for f in files:
        parts = PurePosixPath(f).parts
        for i in range(1, len(parts)):
            folders.add(str(PurePosixPath(*parts[:i])))
    cache = {}

    def read(path):
        if path not in cache:
            with open(str(root / path), encoding="utf-8") as fh:
                cache[path] = fh.read()
        return cache[path]

    findings = []
    for f in sorted(p for p in files if p.lower().endswith(".md")):
        for n, line in strip_code(read(f).splitlines()):
            for target in LINK.findall(line):
                if target.startswith(EXTERNAL):
                    continue
                path_part, _, anchor = target.partition("#")
                path_part = unquote(path_part)
                if path_part:
                    resolved = PurePosixPath(f).parent / path_part
                    norm = []
                    for part in resolved.parts:
                        if part == "..":
                            if not norm:
                                norm = None
                                break
                            norm.pop()
                        elif part != ".":
                            norm.append(part)
                    if norm is None:
                        findings.append((f, n, target, "points outside the repository"))
                        continue
                    dest = str(PurePosixPath(*norm)) if norm else "."
                    dest = dest.rstrip("/")
                    if dest not in tracked and dest not in folders and dest != ".":
                        findings.append((f, n, target, "target is not a tracked file or folder"))
                        continue
                else:
                    dest = f
                if anchor and dest in tracked and dest.lower().endswith(".md"):
                    if unquote(anchor).lower() not in {a.lower() for a in anchors_of(read(dest))}:
                        findings.append((f, n, target, "anchor not found in target"))
    return findings


def main():
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], check=True,
                          capture_output=True, text=True).stdout.strip()
    findings = check(root)
    for f, n, target, why in findings:
        print(f"{f}:{n}: {target} -> {why}")
    print(f"link check: {len(findings)} finding(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
