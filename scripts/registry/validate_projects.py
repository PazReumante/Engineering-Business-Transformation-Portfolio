#!/usr/bin/env python3
"""Validate the master project registry (projects.yaml), schema version 2.

Exit 0 = valid, 1 = schema/content errors, 2 = usage or parse error.
Standard library only: reads a strict YAML subset (see docs/registry.md) and
rejects anything outside it, so the file stays valid for any YAML reader.

Schema v2 implements the minimum fields of the master registry contract
(section 12 of the portfolio master document); the traceability matrix
requirement -> field -> rule -> test is in docs/registry.md.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "projects.yaml"

SCHEMA_VERSION = 2

# Official inventory (single source of scope). The validator checks titles,
# industries, focuses and the declared project status against this table.
# Changing it requires a PR approved by the Board and a matching update of the
# master document; adding a sixth project is out of scope.
OFFICIAL = [
    {"id": "DEG", "order": 1,
     "title_en": "Engineering Degree Project", "industry": "Mining",
     "focus": "Technical and Economic Feasibility",
     "project_status": "in_progress"},
    {"id": "SCADA", "order": 2,
     "title_en": "SCADA Operational Data Processing Toolkit",
     "industry": "Water Treatment", "focus": "Data Automation",
     "project_status": "in_progress"},
    {"id": "RE", "order": 3,
     "title_en": "Real Estate Operations Optimisation",
     "industry": "Real Estate", "focus": "Business Operations",
     "project_status": "in_progress"},
    {"id": "BPA", "order": 4,
     "title_en": "Business Process Automation",
     "industry": "Multiple Industries", "focus": "Process Improvement",
     "project_status": "in_progress"},
    {"id": "AI", "order": 5,
     "title_en": "Applied AI for Business Operations",
     "industry": "Cross-Industry", "focus": "Artificial Intelligence",
     "project_status": "ongoing"},
]
OFFICIAL_BY_ID = {row["id"]: row for row in OFFICIAL}
EXPECTED_IDS = [row["id"] for row in OFFICIAL]
OFFICIAL_CHECKED = ("order", "title_en", "industry", "focus",
                    "project_status")

# The four lifecycle statuses are separate dimensions (section 12 contract).
STATUS_ENUMS = {
    "project_status": {"planned", "in_progress", "ongoing", "complete"},
    "demo_status": {"not_started", "in_progress", "in_review", "live",
                    "not_applicable"},
    "publication_status": {"unpublished", "in_review", "published"},
    "quality_gate_status": {"not_started", "in_progress", "pass", "fail",
                            "not_verified"},
}
OTHER_ENUMS = {
    "test_status": {"not_started", "passing", "failing", "not_verified"},
}
NULLABLE_ENUMS = {
    "project_type": {"professional", "academic", "personal",
                     "reconstruction", "prototype"},
}
REQUIRED_STR = ("id", "slug", "title_en", "title_es", "industry", "focus",
                "owner")
NULLABLE_STR = ("description_en", "description_es", "category", "context",
                "problem", "individual_contribution", "methodology",
                "constraints", "permissions")
LISTS = ("competencies", "stack_verified", "data_sources", "results",
         "limitations", "submodules")
NULLABLE_URL = ("case_url", "demo_url")
NULLABLE_PATH = ("repo_path", "docs_path", "results_evidence_path")
OTHER = ("order", "commit_ref", "release_version", "review_date")

ENUMS = {**STATUS_ENUMS, **OTHER_ENUMS}
FIELDS = (set(REQUIRED_STR) | set(NULLABLE_STR) | set(LISTS)
          | set(NULLABLE_URL) | set(NULLABLE_PATH) | set(OTHER)
          | set(ENUMS) | set(NULLABLE_ENUMS))
TOP_FIELDS = {"schema_version", "projects"}

SLUG_RE = re.compile(r"^0[1-5]-[a-z0-9]+(-[a-z0-9]+)*$")
URL_RE = re.compile(r"^https://[^\s/]+\.[^\s/]+(/\S*)?$")
SHA_RE = re.compile(r"^[0-9a-f]{7,40}$")
VERSION_RE = re.compile(r"^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
REL_PATH_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*(/[A-Za-z0-9_.-]+)*$")
PLAIN_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _./:-]*$")
INT_RE = re.compile(r"^-?[0-9]+$")
# Plain scalars that other YAML readers would turn into dates or floats.
DATE_OR_FLOAT_RE = re.compile(r"^[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}|"
                              r"^-?[0-9_]*\.[0-9_]*([eE][-+]?[0-9]+)?$")
KEY_RE = re.compile(r"^([a-z_][a-z0-9_]*):(?: (.*))?$")
# YAML 1.1 readers turn these plain words into booleans; require quotes.
BOOL_WORDS = {"y", "n", "yes", "no", "true", "false", "on", "off"}


class ParseError(Exception):
    pass


def parse_scalar(raw, lineno):
    if raw in ("null", "~"):
        return None
    if raw == "[]":
        return []
    if INT_RE.match(raw):
        return int(raw)
    if raw.startswith('"'):
        if len(raw) < 2 or not raw.endswith('"') or '"' in raw[1:-1] \
                or "\\" in raw:
            raise ParseError(f"line {lineno}: unsupported quoted string")
        return raw[1:-1]
    if not PLAIN_RE.match(raw) or raw.endswith(" ") or ": " in raw \
            or raw.endswith(":") or raw.lower() in BOOL_WORDS \
            or DATE_OR_FLOAT_RE.match(raw):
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
    """Parse: top-level mapping; 'projects' is a list of mappings whose
    values are scalars, '[]' or block lists of scalars."""
    doc, current, items, seq = {}, None, None, None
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
            current = seq = None
            if raw is None or raw == "":
                items = []
                put(doc, key, items, lineno)
            else:
                items = None
                put(doc, key, parse_scalar(raw, lineno), lineno)
        elif indent == 2 and stripped.startswith("- ") and items is not None:
            current, seq = {}, None
            items.append(current)
            key, raw = split_key(stripped[2:], lineno)
            if raw is None:
                raise ParseError(f"line {lineno}: nested values not supported")
            put(current, key, parse_scalar(raw, lineno), lineno)
        elif indent == 4 and current is not None:
            key, raw = split_key(stripped, lineno)
            if raw is None:
                seq = []
                put(current, key, seq, lineno)
            else:
                seq = None
                put(current, key, parse_scalar(raw, lineno), lineno)
        elif indent == 6 and seq is not None and stripped.startswith("- "):
            value = parse_scalar(stripped[2:], lineno)
            if isinstance(value, list):
                raise ParseError(f"line {lineno}: nested lists not supported")
            seq.append(value)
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
    if len(projects) != len(EXPECTED_IDS):
        errors.append(f"expected exactly {len(EXPECTED_IDS)} projects, "
                      f"found {len(projects)}")
    ids = [p.get("id") for p in projects]
    if sorted(ids, key=str) != sorted(EXPECTED_IDS):
        errors.append(f"project ids must be exactly {EXPECTED_IDS}, "
                      f"found {ids}")
    for p in projects:
        errors.extend(validate_project(p, root))
    return errors


def _is_str(v):
    return isinstance(v, str) and v.strip() != ""


def _in(v, allowed):
    """Type check before membership: lists ('[]') and other unhashable or
    non-string values are schema errors, never exceptions (D-16-01)."""
    return isinstance(v, str) and v in allowed


def validate_project(p, root):
    pid = p.get("id") if _is_str(p.get("id")) else "?"
    errs = []

    def err(msg):
        errs.append(f"{pid}: {msg}")

    for k in sorted(set(p) - FIELDS):
        err(f"unknown field '{k}'")
    for k in sorted(FIELDS - set(p)):
        err(f"missing field '{k}'")

    # Types.
    for k in REQUIRED_STR:
        if k in p and not _is_str(p[k]):
            err(f"'{k}' must be a non-empty string")
    for k in NULLABLE_STR:
        if p.get(k) is not None and not _is_str(p[k]):
            err(f"'{k}' must be null or a non-empty string")
    for k in LISTS:
        if k in p and (not isinstance(p[k], list)
                       or not all(_is_str(i) for i in p[k])):
            err(f"'{k}' must be a list of non-empty strings ('[]' if none)")
    for k, allowed in ENUMS.items():
        if k in p and not _in(p[k], allowed):
            err(f"{k} must be one of {sorted(allowed)}")
    for k, allowed in NULLABLE_ENUMS.items():
        if p.get(k) is not None and not _in(p[k], allowed):
            err(f"{k} must be null or one of {sorted(allowed)}")
    for k in NULLABLE_URL:
        v = p.get(k)
        if v is not None and (not isinstance(v, str) or not URL_RE.match(v)):
            err(f"{k} must be null or an https URL")
    v = p.get("commit_ref")
    if v is not None and (not isinstance(v, str) or not SHA_RE.match(v)):
        err("commit_ref must be null or a 7-40 char lowercase hex SHA")
    v = p.get("release_version")
    if v is not None and (not isinstance(v, str) or not VERSION_RE.match(v)):
        err("release_version must be null or a quoted 'vMAJOR.MINOR.PATCH'")
    v = p.get("review_date")
    if "review_date" in p and (not isinstance(v, str) or not DATE_RE.match(v)):
        err("review_date must be a quoted 'YYYY-MM-DD' date")

    # Official inventory.
    official = OFFICIAL_BY_ID.get(pid) if pid != "?" else None
    if official:
        for k in OFFICIAL_CHECKED:
            if k in p and p[k] != official[k]:
                err(f"{k} must match the official inventory "
                    f"({official[k]!r}), found {p[k]!r}")
    slug = p.get("slug")
    if isinstance(slug, str):
        if not SLUG_RE.match(slug):
            err("slug must look like 'NN-kebab-case'")
        elif official and not slug.startswith(f"0{official['order']}-"):
            err(f"slug must start with '0{official['order']}-'")

    # URLs stay null until the target exists; statuses must agree with them.
    live = p.get("demo_status") == "live"
    if live != (p.get("demo_url") is not None):
        err("demo_url must be set if and only if demo_status is 'live'")
    published = p.get("publication_status") == "published"
    if published != (p.get("case_url") is not None):
        err("case_url must be set if and only if publication_status is "
            "'published'")
    # Nothing goes public without a passed quality gate.
    if (live or published) and p.get("quality_gate_status") != "pass":
        err("a live demo or published case requires quality_gate_status "
            "'pass'")
    # Observed results need method and evidence.
    if p.get("results") and p.get("results_evidence_path") is None:
        err("results require results_evidence_path (method and evidence)")

    # Paths stay null until they exist, always inside the project folder.
    repo_path = p.get("repo_path")
    if repo_path is not None:
        if not isinstance(repo_path, str):
            err("repo_path must be null or a relative path")
            repo_path = None
        elif repo_path != slug:
            err("repo_path must equal slug when set")
        elif not (root / repo_path / "README.md").is_file():
            err(f"repo_path '{repo_path}' has no README.md (keep null until "
                f"it exists)")
    for k, want_dir in (("docs_path", True), ("results_evidence_path", False)):
        v = p.get(k)
        if v is None:
            continue
        if not isinstance(v, str) or not REL_PATH_RE.match(v) \
                or ".." in v.split("/"):
            err(f"{k} must be a relative path")
        elif repo_path is None or not v.startswith(f"{repo_path}/"):
            err(f"{k} must be inside repo_path")
        elif want_dir and not (root / v).is_dir():
            err(f"{k} '{v}' is not an existing directory")
        elif not want_dir and not (root / v).is_file():
            err(f"{k} '{v}' is not an existing file")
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
