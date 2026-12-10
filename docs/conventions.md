# Repository conventions and project template

Status: proposed (P02-004, FRO-3). Owner: Software Architect. Reviewer: Repository Engineer. Approval: Paz.

This document sets the naming, structure and documentation rules for the five portfolio projects (DEG, SCADA, RE, BPA, AI), and explains how to use the project template in [`templates/project/`](../templates/project/README.md).

**Source note:** the master document §13 was not available in the repository or the task when this was written. The template follows the "Repository Standards" section of the root [README](../README.md), the registry proposed in FRO-6 (`projects.yaml`, `docs/registry.md`) and the demo contract proposed in FRO-9 (`docs/demo-contract.md`). Neither is on `main` yet, so they are cited by name, not linked. It must be checked against §13 before approval (see [Open items](#open-items)).

## 1. Structure

### 1.1 Repository root

```text
/
├── README.md                 portfolio overview and official table of 5 projects
├── projects.yaml             master registry (single source of truth; proposed in FRO-6)
├── NN-project-slug/          one folder per project, created from templates/project/
├── docs/                     cross-project documents (conventions, registry, demo contract)
│   └── adr/                  architecture decision records
├── templates/project/        project template (this document, §2)
├── scripts/                  automation (CI checks, validators), grouped by purpose
├── tests/                    tests for scripts/, mirroring its subfolders
└── .github/                  CI workflows and scanner rules
```

No other top-level folders without an ADR or a reviewed PR that updates this section.

### 1.2 Project folder

| Path | Required | Content |
|---|---|---|
| `README.md` | Yes | Case summary: problem, decision, result, how to review, evidence labels |
| `docs/business-context.md` | Yes | Organisation, stakeholders, why it mattered |
| `docs/problem-statement.md` | Yes | Problem, constraints, out of scope |
| `docs/solution-design.md` | Yes | Options, decision, assumptions |
| `docs/implementation.md` | Yes | Steps, tools, how to reproduce |
| `docs/business-impact.md` | Yes | Results with evidence and limits |
| `docs/lessons-learned.md` | Yes | What worked, what to change, next steps |
| `deliverables/executive-summary.md` | Yes | One-page summary |
| `assets/README.md` | Yes | Index of figures and diagrams, with source and alt text |
| `docs/<topic>.md` | Optional | Extra technical notes (for example `technical-analysis.md`) |
| `data/README.md` | Only with data | Provenance, generator, seed and licence; "synthetic" label (demo contract DC-21) |
| `references/README.md` | Only with references | Bibliography and standards cited |
| `demo/` | Only with a demo | Demo code, with its own `README.md` (install, run, test) and tests (DC-20 to DC-23) |

The required set maps one to one to the root README "Repository Standards": README, Business Context, Problem Statement, Solution Design, Implementation, Business Impact, Lessons Learned, Documentation (`docs/`), Deliverables and Assets.

### 1.3 No empty folders

A folder exists only when it holds real content. Placeholder files (`.gitkeep`, `.keep`) do not count. Optional folders are created together with their first real file, never in advance. CI enforces this (§4).

## 2. Using the template

1. Check the project's `slug` in `projects.yaml`.
2. Copy `templates/project/` to `<slug>/` at the root.
3. Replace every `{{...}}` placeholder and delete every `<!-- TEMPLATE: ... -->` comment. A file still containing `{{` is not ready for review.
4. Set `repo_path` in `projects.yaml` to the slug (the registry validator then requires `<slug>/README.md`).
5. Open a PR. The reviewer checks it against §3 and the common rules.

## 3. Naming

| Item | Rule | Example |
|---|---|---|
| Project folder | `NN-kebab-case`, where `NN` is the registry `order` and the rest is the registry `slug` | `02-scada-operational-data-processing-toolkit` |
| Markdown files | lowercase `kebab-case.md`, English, no numeric prefix | `business-impact.md` |
| Index file of a folder | `README.md` (uppercase) | `assets/README.md` |
| Assets | lowercase `kebab-case`, descriptive, open formats (`.svg`, `.png`, `.csv`) | `cash-flow-sensitivity.svg` |
| Scripts | `snake_case.py`, grouped in `scripts/<purpose>/` | `scripts/ci/check_structure.py` |
| Tests | `test_<module>.py` in `tests/<purpose>/` | `tests/ci/test_structure.py` |
| ADRs | `docs/adr/ADR-NNN-kebab-title.md`, numbers never reused | `ADR-002-pyodide.md` |
| Branches | `fro-<task number>/<short-kebab-description>` | `fro-3/project-template` |
| Commits | Conventional Commits: `type(scope): summary`, with the task ID (P0x-NNN) in the body or summary | `docs(template): add project template (P02-004)` |

Office formats (`.xlsx`, `.xlsm`, `.docx`, `.pptx`, `.pdf`) are blocked by CI because private originals must never reach the repository. Exceptions need a decision recorded in an ADR and a change to `.github/forbidden-files.txt`.

## 4. Documentation rules

- **One claim, one label.** Each document in `docs/` and `deliverables/` starts with an evidence label: historical (declared), inspected artefact, reconstruction, simulation or prototype. The README explains the labels.
- **No invented facts.** No experience, authorship, metric or result without evidence. If something was not measured, say so in `business-impact.md`.
- **Privacy.** No original company files, names, figures or personal data. Data is synthetic, generated from scratch, and labelled as synthetic wherever it appears.
- **Links.** Relative links only inside the repository. Every document links to the previous and next document in the reading order of the README.
- **Language.** File names and template headings are in English. Body text may be Spanish or English, but one language per document. Visitor-facing demo text is ES/EN (DC-19).
- **Markdown.** Must pass `markdownlint-cli2` with the repository config. One H1 per file, matching the document's purpose.
- **Status.** Project status lives only in `projects.yaml`. The README may repeat it but must match.

## 5. Verification

CI job `structure` runs `python3 scripts/ci/check_structure.py`:

| Rule | Check |
|---|---|
| S1 | No tracked folder contains only placeholder files |
| S2 | Every `NN-kebab-case` folder at the root has a `README.md` |
| S3 | `templates/project/` contains every required file of §1.2 |

Unit tests: `python3 -m unittest discover -s tests/ci`.

Naming (§3) and documentation (§4) rules are checked by the PR reviewer. They are not automated yet, because the existing DEG folder predates them (see Open items) and a script would fail on it.

## Design decisions

- **Template as a plain folder copy**, rather than a generator (cookiecutter or similar). There are only five projects and no new ones are allowed, so a generator would add a dependency for five uses.
- **Mandatory files are few; optional folders appear only with content.** This keeps the "no empty folders" rule true by construction, instead of shipping `.gitkeep` files that CI would then reject.
- **Structure check in CI with the standard library**, like the existing scanners. No new dependency.
- **Naming not enforced by script yet.** Enforcing it now would block CI on DEG. A reviewer checks it until DEG is migrated; then the rule can move into `check_structure.py`.
- **Consequences:** every new project starts with nine files to fill in. DEG does not follow §1.2 and §3 yet and needs its own migration task. Changes to this document go through a PR reviewed by the Software Architect and approved by Paz.

## Open items

1. **Check against master §13.** The master document was not available to the author. Before approval, a reviewer with access must compare §13 with §1 and §2 here and record differences in the PR.
2. **DEG migration (follow-up task, not in this PR).** `01-engineering-degree-project/` uses numbered `docs/NN_Title.md` files, has misspelled names (`references/standars.md`, `assets/worflow.md`), and has no `assets/README.md` or `docs/` files matching §1.2. Renaming affects links and needs its own PR.
3. **`.xlsm` for SCADA.** The forbidden-files rule blocks `.xlsm`, which is a SCADA deliverable. This is already raised in FRO-11 and needs an ADR before SCADA starts.
