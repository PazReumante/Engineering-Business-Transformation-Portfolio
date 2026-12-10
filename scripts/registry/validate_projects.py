#!/usr/bin/env python3
"""Validate the master project registry (projects.yaml).

Exit 0 = valid, 1 = schema/content errors, 2 = usage or parse error.
Standard library only: reads a strict YAML subset (see docs/registry.md) and
rejects anything outside it, so the file stays valid for any YAML reader.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "projects.yaml"

SCHEMA_VERSION = 1
EXPECTED = [("DEG", 1), ("SCADA", 2), ("RE", 3), ("BPA", 4), ("AI", 5)]

ENUMS = {
    "content_status": {"planned", "in_progress", "in_review", "complete"},
    "demo_status": {"not_started", "in_progress", "in_review", "live",
                    "not_applicable"},
    "publication_status": {"unpublished", "in_review", "published"},
}
REQUIRED_STR = ("id", "slug", "title", "industry", "focus")
NULLABLE_URL = ("case_url", "demo_url")
FIELDS = set(REQUIRED_STR) | {"order", "repo_path"} | set(ENUMS) | set(NULLABLE_URL)
TOP_FIELDS = {"schema_version", "projects"}

SLUG_RE = re.compile(r"^0[1-5]-[a-z0-9]+(-[a-z0-9]+)*$")
URL_RE = re.compile(r"^https://[^\s/]+\.[^\s/]+(/\S*)?$")
PLAIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _./:-]*$")
INT_RE = re.compile(r"^-?[0-9]+$")
KEY_RE = re.compile(r"^([a-z_][a-z0-9_]*):(?: (.*))?$")
# YAML 1.1 readers turn these plain words into booleans; require quotes.
BOOL_WORDS = {"y", "n", "yes", "no", "true", "false", "on", "off"}


class ParseError(Exception):
    pass


def parse_scalar(raw, lineno):
    if raw in ("null", "~"):
        return None
    if INT_RE.match(raw):
        return int(raw)
    if raw.startswith('"'):
        if len(raw) < 2 or not raw.endswith('"') or '"' in raw[1:-1] \
                or "\\" in raw:
            raise ParseError(f"line {lineno}: unsupported quoted string")
        return raw[1:-1]
    if not PLAIN_RE.match(raw) or raw.endswith(" ") or ": " in raw \
            or raw.endswith(":") or raw.lower() in BOOL_WORDS:
        raise ParseError(f"line {lineno}: plain scalar must be double-quoted")
    return raw


def split_key(text, lineno):
    m = KEY_RE.match(text)
    if not m:
        raise ParseError(f"line {lineno}: expected 'key: value'")
    return m.group(1), m.group(2)


def put(mapping, key, value, lineno):
    if key in mapping:
        raise ParseError(f"line {lineno}: duplicate key '{key}'")
    mapping[key] = value


def load_subset(text):
    """Parse: top-level mapping; 'projects' is a list of flat mappings."""
    doc, current, items = {}, None, None
    for lineno, line in enumerate(text.splitlines(), 1):
        if "\t" in line:
            raise ParseError(f"line {lineno}: tabs are not allowed")
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if line != line.rstrip():
            raise ParseError(f"line {lineno}: trailing whitespace")
        indent = len(line) - len(line.lstrip(" "))
        if indent == 0:
            key, raw = split_key(line, lineno)
            current = None
            if raw is None or raw == "":
                items = []
                put(doc, key, items, lineno)
            else:
                items = None
                put(doc, key, parse_scalar(raw, lineno), lineno)
        elif indent == 2 and stripped.startswith("- ") and items is not None:
            current = {}
            items.append(current)
            key, raw = split_key(stripped[2:], lineno)
            if raw is None:
                raise ParseError(f"line {lineno}: nested values not supported")
            put(current, key, parse_scalar(raw, lineno), lineno)
        elif indent == 4 and current is not None:
            key, raw = split_key(stripped, lineno)
            if raw is None:
                raise ParseError(f"line {lineno}: nested values not supported")
            put(current, key, parse_scalar(raw, lineno), lineno)
        else:
            raise ParseError(f"line {lineno}: unsupported structure/indentation")
    return doc


def validate(doc, root=ROOT):
    errors = []
    extra = set(doc) - TOP_FIELDS
    missing = TOP_FIELDS - set(doc)
    if extra:
        errors.append(f"unknown top-level keys: {sorted(extra)}")
    if missing:
        errors.append(f"missing top-level keys: {sorted(missing)}")
    if doc.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    projects = doc.get("projects")
    if not isinstance(projects, list):
        errors.append("'projects' must be a list")
        return errors
    if len(projects) != len(EXPECTED):
        errors.append(f"expected exactly {len(EXPECTED)} projects, "
                      f"found {len(projects)}")
    ids = [p.get("id") for p in projects]
    if sorted(ids, key=str) != sorted([i for i, _ in EXPECTED]):
        errors.append(f"project ids must be exactly "
                      f"{[i for i, _ in EXPECTED]}, found {ids}")
    for p in projects:
        errors.extend(validate_project(p, root))
    return errors


def validate_project(p, root):
    pid = p.get("id", "?")
    errs = []

    def err(msg):
        errs.append(f"{pid}: {msg}")

    for k in sorted(set(p) - FIELDS):
        err(f"unknown field '{k}'")
    for k in sorted(FIELDS - set(p)):
        err(f"missing field '{k}'")
    for k in REQUIRED_STR:
        if k in p and (not isinstance(p[k], str) or not p[k].strip()):
            err(f"'{k}' must be a non-empty string")
    expected_order = dict(EXPECTED).get(pid)
    if "order" in p and p["order"] != expected_order:
        err(f"order must be {expected_order}")
    slug = p.get("slug")
    if isinstance(slug, str):
        if not SLUG_RE.match(slug):
            err("slug must look like 'NN-kebab-case'")
        elif expected_order and not slug.startswith(f"0{expected_order}-"):
            err(f"slug must start with '0{expected_order}-'")
    for k, allowed in ENUMS.items():
        if k in p and p[k] not in allowed:
            err(f"{k} must be one of {sorted(allowed)}")
    for k in NULLABLE_URL:
        v = p.get(k)
        if v is not None and (not isinstance(v, str) or not URL_RE.match(v)):
            err(f"{k} must be null or an https URL")
    # URLs stay null until the target exists; statuses must agree with them.
    live = p.get("demo_status") == "live"
    if live != (p.get("demo_url") is not None):
        err("demo_url must be set if and only if demo_status is 'live'")
    published = p.get("publication_status") == "published"
    if published != (p.get("case_url") is not None):
        err("case_url must be set if and only if publication_status is "
            "'published'")
    repo_path = p.get("repo_path")
    if repo_path is not None:
        if repo_path != slug:
            err("repo_path must equal slug when set")
        elif not (root / repo_path / "README.md").is_file():
            err(f"repo_path '{repo_path}' has no README.md (keep null until "
                f"it exists)")
    return errs


def main(argv):
    path = Path(argv[1]) if len(argv) > 1 else REGISTRY
    try:
        doc = load_subset(path.read_text(encoding="utf-8"))
    except (OSError, ParseError) as exc:
        print(f"{path}: {exc}", file=sys.stderr)
        return 2
    errors = validate(doc, root=path.resolve().parent)
    for e in errors:
        print(f"{path.name}: {e}")
    if errors:
        print(f"{len(errors)} error(s)")
        return 1
    print(f"{path.name}: OK ({len(doc['projects'])} projects)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
