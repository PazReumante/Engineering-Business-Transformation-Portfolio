# Project registry (`projects.yaml`)

`projects.yaml` at the repository root is the single source of truth for the portfolio projects. The README table and future demos must read from it instead of keeping their own lists.

Validator: `python3 scripts/registry/validate_projects.py [path]` (exit 0 valid, 1 schema errors, 2 parse error). CI runs it in the `registry` job together with its unit tests (`tests/registry`).

Current schema: **version 2**. It implements the minimum fields of the master registry contract (section 12 of the portfolio master document). Version 1 had a single `content_status` and lacked most minimum fields; it is no longer accepted.

## Invariants

- Exactly 5 projects with ids `DEG`, `SCADA`, `RE`, `BPA`, `AI` and `order` 1 to 5. Four or six entries fail. Submodules are a field inside an entry, never entries.
- `title_en`, `industry`, `focus` and `project_status` must match the official inventory embedded in the validator (`OFFICIAL`). Changing that table requires the repository owner's approval and the same change in the master document.
- Every field is present in every entry; unknown fields fail. When there is no verified evidence for a value it is an explicit `null` (or `[]` for lists). Nothing is filled in to look complete.
- Four separate lifecycle statuses, each mandatory and independent:
  - `project_status` (declared baseline of the project): `planned`, `in_progress`, `ongoing`, `complete`
  - `demo_status`: `not_started`, `in_progress`, `in_review`, `live`, `not_applicable`
  - `publication_status`: `unpublished`, `in_review`, `published`
  - `quality_gate_status`: `not_started`, `in_progress`, `pass`, `fail`, `not_verified`
- `test_status`: `not_started`, `passing`, `failing`, `not_verified`.
- References stay `null` until they exist and have been checked:
  - `demo_url` is set if and only if `demo_status` is `live`.
  - `case_url` is set if and only if `publication_status` is `published`.
  - A live demo or a published case requires `quality_gate_status: pass`.
  - URLs must be `https://`. `commit_ref` is a hex SHA; `release_version` is a quoted `vMAJOR.MINOR.PATCH`.
- Paths are `null` until they exist: `repo_path` must equal `slug` and contain a `README.md`; `docs_path` (directory) and `results_evidence_path` (file) must exist inside `repo_path`.
- `results` (observed results) are only allowed together with `results_evidence_path`, the document that states method and evidence.
- `slug` is `NN-kebab-case`, where `NN` matches `order`.

## Traceability: section 12 → field → rule → test

Tests are in `tests/registry/test_validate_projects.py`. `test_absence_of_each_field_fails` covers the absence of every field below.

| Section 12 requirement | Field(s) | Rule | Test(s) |
|---|---|---|---|
| Exactly five entries | `projects` | 5 entries, fixed ids | `CountTests` |
| Stable identifier and slug | `id`, `order`, `slug` | fixed ids/order; `NN-kebab-case` | `CountTests`, `test_wrong_slug_fails`, `test_mismatch_fails` |
| Title ES/EN | `title_en`, `title_es` | non-empty; `title_en` = official | `test_required_strings_cannot_be_null_or_empty`, `test_mismatch_fails` |
| Description ES/EN | `description_en`, `description_es` | null or non-empty text | `test_nullable_strings_accept_null_and_text` |
| Sector and focus validated against the official table | `industry`, `focus` | = official | `test_entries_match_official_table`, `test_mismatch_fails` |
| Category and competencies | `category`, `competencies` | null/text; list | `test_nullable_strings_…`, `test_lists_reject_scalars_and_empty_items` |
| Type (professional, academic, personal, reconstruction, prototype) | `project_type` | null or enum | `test_project_type_enum` |
| Separate `project_status`, `demo_status`, `publication_status`, `quality_gate_status` | the four statuses | mandatory enums, independent | `StatusTests` (absence and bad value of each) |
| Context, problem, individual contribution | `context`, `problem`, `individual_contribution` | null or text | `test_nullable_strings_…` |
| Verified stack, methodology | `stack_verified`, `methodology` | list; null or text | `test_lists_…`, `test_nullable_strings_…` |
| Data sources, constraints and permissions | `data_sources`, `constraints`, `permissions` | list; null or text | `test_lists_…`, `test_nullable_strings_…` |
| References to documentation and code | `docs_path`, `repo_path` | null until it exists | `test_docs_path_rules`, `test_repo_path_must_exist`, `test_repo_path_must_equal_slug` |
| Commit or release; `release_version` null until it exists | `commit_ref`, `release_version` | null or valid format | `test_commit_ref_and_release_version_format`, `test_unverified_references_are_null` |
| Demo URL null until it exists | `demo_url`, `case_url` | coupled to status; https | `UrlAndPathTests` |
| Observed results with method and evidence | `results`, `results_evidence_path` | results need an existing evidence file | `test_results_require_evidence_path`, `test_results_with_existing_evidence_pass` |
| Limitations | `limitations` | list | `test_lists_…` |
| Version, review date, test status, owner | `release_version`, `review_date`, `test_status`, `owner` | format; quoted ISO date; enum; non-empty | `test_review_date_format`, `StatusTests`, `test_required_strings_…` |
| Submodules are internal fields, not entries | `submodules` | list inside the entry | `test_lists_…`, `CountTests` |

## Field reference

| Field | Type |
|---|---|
| `id`, `slug`, `title_en`, `title_es`, `industry`, `focus`, `owner` | non-empty string |
| `order` | integer 1 to 5 |
| `description_en`, `description_es`, `category`, `context`, `problem`, `individual_contribution`, `methodology`, `constraints`, `permissions` | string or null |
| `competencies`, `stack_verified`, `data_sources`, `results`, `limitations`, `submodules` | list of strings (`[]` if none) |
| `project_type` | enum or null |
| `project_status`, `demo_status`, `publication_status`, `quality_gate_status`, `test_status` | enum (string; `[]` or other types are schema errors) |
| `repo_path`, `docs_path`, `results_evidence_path` | relative path or null |
| `commit_ref` | hex SHA or null |
| `release_version` | `"vX.Y.Z"` or null |
| `case_url`, `demo_url` | https URL or null |
| `review_date` | `"YYYY-MM-DD"` |

`owner` is a role, not a personal name. Public fields never name employers, clients, sites, financial entities or third parties; use generic descriptors.

## Restricted YAML subset

The validator uses only the Python standard library (like the rest of CI), so it reads a strict subset of YAML and rejects anything else. The file stays valid YAML for any other reader.

- Top-level `key: value` pairs; `projects` is a list of mappings (2-space list indent, 4-space field indent). A field is a scalar, `[]`, or a block list of scalars (6-space `- item`).
- Scalars: `null`, integers, plain words (`A-Z a-z 0-9 space _ . / : -`) or double-quoted strings without escapes.
- Not allowed: inline comments, tabs, flow style other than `[]`, anchors, multi-line strings, duplicate keys, nested lists, and unquoted `yes/no/true/false/on/off`, dates or decimals (other readers would convert them).

## Type robustness (prevention measure for defect D-16-01)

Any value the parser accepts (`null`, integer, string, `[]` or a list) may appear in any field. The validator must report it as a schema error and exit with code 1, never raise an exception. Rules:

- Check the type before any set or dictionary lookup (`_in()` for enums; `id` and `repo_path` are type-checked before use).
- `TypeRobustnessTests` puts every parser value type into every field, checks `[]` in each of the six enum fields, and runs the CLI to confirm there is no traceback.
- A new field or rule is not accepted until it passes `TypeRobustnessTests` unchanged.

## Changing the schema

Adding or removing a field or enum value changes `schema_version`, updates the traceability table above and requires a PR approved by the repository owner. Adding a sixth project is out of scope (portfolio scope is fixed at 5).
