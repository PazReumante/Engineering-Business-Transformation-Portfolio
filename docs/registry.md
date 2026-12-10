# Project registry (`projects.yaml`)

`projects.yaml` at the repository root is the single source of truth for the portfolio projects. The site, the README table and future demos must read from it instead of keeping their own lists.

Validator: `python3 scripts/registry/validate_projects.py [path]` (exit 0 valid, 1 schema errors, 2 parse error). CI runs it in the `registry` job together with its unit tests (`tests/registry`).

## Invariants

- Exactly 5 projects with ids `DEG`, `SCADA`, `RE`, `BPA`, `AI` and `order` 1 to 5. Four or six entries fail.
- No unknown or missing fields.
- Statuses are separate fields and change independently:
  - `content_status`: `planned`, `in_progress`, `in_review`, `complete`
  - `demo_status`: `not_started`, `in_progress`, `in_review`, `live`, `not_applicable`
  - `publication_status`: `unpublished`, `in_review`, `published`
- URLs stay `null` until the target exists:
  - `demo_url` is set if and only if `demo_status` is `live`.
  - `case_url` is set if and only if `publication_status` is `published`.
  - URLs must be `https://`.
- `repo_path` is `null` until the folder exists; when set it must equal `slug` and contain a `README.md`.
- `slug` is `NN-kebab-case`, where `NN` matches `order`.

## Field reference

| Field | Type | Notes |
|---|---|---|
| `id` | string | One of the 5 fixed ids |
| `order` | integer | 1 to 5, fixed per id |
| `slug` | string | Folder name and URL segment |
| `title`, `industry`, `focus` | string | Display text, taken from the root README |
| `content_status`, `demo_status`, `publication_status` | enum | See above |
| `repo_path` | string or null | Project folder in this repository |
| `case_url`, `demo_url` | https URL or null | Public pages, only when live |

## Restricted YAML subset

The validator uses only the Python standard library (like the rest of CI), so it reads a strict subset of YAML and rejects anything else. The file stays valid YAML for any other reader.

- Top-level `key: value` pairs; `projects` is a list of flat mappings (2-space list indent, 4-space field indent).
- Scalars: `null`, integers, plain words (`A-Z a-z 0-9 space _ . / : -`) or double-quoted strings without escapes.
- Not allowed: inline comments, tabs, flow style (`[]`, `{}`), anchors, multi-line strings, duplicate keys, unquoted `yes/no/true/false/on/off`.

## Changing the schema

Adding or removing a field or enum value changes `schema_version` and requires a PR reviewed by the Software Architect. Adding a sixth project is out of scope (portfolio scope is fixed at 5).
