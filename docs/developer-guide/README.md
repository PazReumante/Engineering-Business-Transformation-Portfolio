# Developer guide

Spanish version: [README.es.md](README.es.md).

This guide explains how to work on this repository: set it up, run the checks that CI runs, follow the branch and pull request rules, understand `projects.yaml` and add content to a project. Every command below was run from a clean clone of `main` on 2026-12-14 with Python 3.13 (CI uses 3.12), and the counts shown are what that run printed.

It is a how-to guide. The rules behind it live in [docs/conventions.md](../conventions.md), [docs/registry.md](../registry.md) and [docs/demo-contract.md](../demo-contract.md); this guide links to them instead of repeating them.

## 1. Requirements

| Tool | Needed for | Notes |
|---|---|---|
| Git | everything | |
| Python 3.12 or newer | CI scanners, registry validator, project tests, lint and type checks | CI uses 3.12. The CI scripts use only the standard library; the project code needs 3.10 or newer. |
| Node.js with `npx` | Markdown lint | CI runs `markdownlint-cli2` 0.17.2 through `npx`. |
| `pip` and `venv` | project tests and quality tools | Each project pins its dependencies in its `requirements.txt`; `requirements-dev.txt` pins `ruff`, `mypy` and `pytest-cov`. |

## 2. Clone

```bash
git clone https://github.com/PazReumante/Engineering-Business-Transformation-Portfolio.git
cd Engineering-Business-Transformation-Portfolio
```

## 3. Install

The repository's own CI tooling (`scripts/`, `tests/`) needs no installation: it uses the Python standard library.

Each project declares its own dependencies; SCADA is the only one that needs more than `pytest`. Use one virtual environment for everything (`.venv/` is ignored by Git):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
for p in 0*/; do .venv/bin/pip install -r "$p/requirements.txt"; done
```

## 4. Run the CI checks locally

CI (`.github/workflows/ci.yml`) has nine jobs; `docs-impact` runs only on pull requests. Two more workflows run on their own: CodeQL (`codeql.yml`) and OpenSSF Scorecard (`scorecard.yml`), whose results appear in the repository's Security tab. Run the commands below before opening a pull request, from the repository root.

| CI job | Command | Expected result |
|---|---|---|
| `tests` | `python3 -m unittest discover -s tests/ci` | `Ran 37 tests` ... `OK` |
| `registry` (tests) | `python3 -m unittest discover -s tests/registry` | `Ran 43 tests` ... `OK` |
| `registry` (validation) | `python3 scripts/registry/validate_projects.py` | `projects.yaml: OK (5 projects)`, exit 0 |
| `secrets-scan` | `python3 scripts/ci/scan_secrets.py` | `secret scan: 0 finding(s)`, exit 0 |
| `secrets-scan` (history) | `python3 scripts/ci/scan_secrets.py --history` | `secret history scan (--all): N commit(s), 0 finding(s)`, exit 0. Needs full history: in a shallow clone run `git fetch --unshallow` first |
| `forbidden-terms` | `python3 scripts/ci/scan_forbidden.py` | `forbidden-terms scan: 0 finding(s)`, exit 0 |
| `structure` | `python3 scripts/ci/check_structure.py` | `structure: OK`, exit 0 |
| `lint` | `npx --yes markdownlint-cli2@0.17.2` | `Summary: 0 error(s)` |
| `lint` (Python) | `ruff check .` (rules in `ruff.toml`) | `All checks passed!` |
| `links` | `python3 scripts/ci/check_links.py` | `link check: 0 finding(s)`, exit 0. Internal links and anchors only; external links are not checked |
| `projects-tests` (types) | `mypy --ignore-missing-imports src`, run inside each project folder | `Success: no issues found` in each of the five projects |
| `projects-tests` (tests) | `python -m pytest -q tests --cov=src --cov-branch --cov-fail-under=90`, run inside each project folder | all tests pass and branch coverage is 90 % or more in each of the five projects |

Notes:

- `scan_forbidden.py` prints a warning that `FORBIDDEN_TERMS_PRIVATE` is not set. That is expected locally: the private term list is a CI secret ([.github/CI-README.md](../../.github/CI-README.md)). Locally only the public list is checked, so a green local run does not prove the private list passes.
- The scanners and the structure check read `git ls-files`, so they only see files that are tracked. Run `git add` on new files before running them. The exception is `scan_secrets.py --history`, which reads committed history: uncommitted changes are not in it.
- A non-zero exit code means findings. Each finding is printed with its rule ID.

### Project tests

CI runs every project's tests on each pull request. To run them yourself, use `pytest` from the project folder; `unittest discover` does not find the SCADA tests.

```bash
for p in 0*/; do (cd "$p" && ../.venv/bin/python -m pytest -q tests); done
```

| Project | Tests on 2026-12-14 | Branch coverage |
|---|---|---|
| DEG | 23 | 98 % |
| SCADA | 77 | 92 % |
| RE | 67 | 96 % |
| BPA | 21 | 94 % |
| AI | 5 | 96 % |

SCADA's suite takes about one and a half minutes; the others take a few seconds.

## 5. Branches and pull requests

- Start from an up-to-date `origin/main`, never from another task's branch:

  ```bash
  git fetch origin
  git checkout -b <task-id>/<short-kebab-description> origin/main
  ```

- Branch name: `<task-id>/<short-kebab-description>`, task ID in lowercase (for example `fro-26/doc-01-public-docs`). See [conventions §3.1](../conventions.md).
- Commits use Conventional Commits, `type(scope): summary`, with the task ID in the summary or body.
- One task, one branch, one pull request. Do not mix tasks.
- Before opening the pull request, merge or rebase `origin/main` into your branch and run every check in section 4.
- Fill in the pull request description: what changes, how to verify (exact commands), user impact, development impact and documentation updated (or "Documentation: not applicable" with the reason).
- Each pull request updates the documentation it affects in the same change: the project README, this guide or the [user manual](../user-manual/README.md), in English and Spanish.
- Pull requests are reviewed and approved by the repository owner, who also merges. Nobody merges to `main` or publishes without that approval.

## 6. How `projects.yaml` works

`projects.yaml` at the repository root is the single source of truth for the five portfolio projects: `DEG`, `SCADA`, `RE`, `BPA` and `AI`. Other documents and future demos read from it instead of keeping their own lists. The full rules, with the test that covers each, are in [docs/registry.md](../registry.md). In short:

- There are exactly five entries. Adding or removing one fails validation.
- Every field is present in every entry. A value that is not verified is an explicit `null` (or `[]` for lists). Nothing is filled in to look complete.
- Four independent statuses: `project_status`, `demo_status`, `publication_status`, `quality_gate_status` (plus `test_status`).
- References stay `null` until they exist: `demo_url` only when `demo_status` is `live`, `case_url` only when `publication_status` is `published`, and either requires `quality_gate_status: pass`.
- `repo_path` must equal the project `slug` and contain a `README.md`; `docs_path` and `results_evidence_path` must exist inside it.
- `results` are only allowed together with `results_evidence_path`.
- The file uses a restricted YAML subset: no inline comments, no anchors, no flow style except `[]`; quote strings with special characters, dates and versions.

The validator is `scripts/registry/validate_projects.py`:

```bash
python3 scripts/registry/validate_projects.py            # validates ./projects.yaml
python3 scripts/registry/validate_projects.py path.yaml  # validates another file
```

Exit code 0 means valid, 1 means schema errors (listed one per line) and 2 means the file could not be parsed. The `title_en`, `industry`, `focus` and `project_status` values must match the official inventory embedded in the validator; changing it needs the repository owner's approval.

When you change a project's status or add its first real artefact, update its `projects.yaml` entry in the same pull request and re-run the validator.

## 7. Add content to a project

Follow [docs/conventions.md](../conventions.md); the steps are:

1. Find the project's `slug` in `projects.yaml`.
2. Copy `docs/templates/project/` to `<slug>/` at the repository root. Leave out `assets/` until the project has its first figure.
3. Replace every `{{...}}` placeholder and delete every `<!-- TEMPLATE: ... -->` comment. A file that still contains `{{` is not ready for review.
4. Add `src/`, `demo/`, `data/`, `tests/`, `.env.example` and the dependency manifest only when there is real content for them. Folders are created together with their first real file, never in advance.
5. Set `repo_path` in `projects.yaml` to the slug.
6. Run the checks in section 4 and open a pull request.

Rules that CI enforces and reviewers check:

- No empty folders and no placeholder files (`.gitkeep`, `.keep`): `check_structure.py` rule S1.
- Every project folder has a `README.md` (rule S2); the template keeps its mandatory files (rule S3).
- No Office files (`.xlsx`, `.docx`, `.pptx`, `.pdf` and similar) except the exact paths listed in [.github/CI-README.md](../../.github/CI-README.md).
- No secrets, and no names of companies, sites or third parties.
- Data is real: a public dataset with its source and licence, or my own work without names, with source, licence and every transformation in `data/README.md`. No data is invented or generated.
- A demo must meet every applicable requirement of the [demo contract](../demo-contract.md) before its `demo_status` can become `in_review` or `live`.
- State what each piece of work is: original work, rebuilt on public data or today's improvement. Do not claim results without evidence.

## 8. Where things are

| Path | Content |
|---|---|
| `projects.yaml` | Project registry |
| `docs/` | Conventions, registry, demo contract, privacy, ADRs, project template and these guides |
| `scripts/ci/`, `scripts/registry/` | CI scanners, structure check, registry validator |
| `tests/ci/`, `tests/registry/` | Unit tests for those scripts |
| `.github/` | CI workflow, scanner rules, CI notes |
| `01-…` to `05-…` | One folder per project |
