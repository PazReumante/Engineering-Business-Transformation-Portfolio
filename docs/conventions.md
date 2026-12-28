# Repository conventions and project template

Status: proposed. Changes arrive by pull request and are approved by the repository owner.

This document sets the naming, structure and documentation rules for the five portfolio projects (DEG, SCADA, RE, BPA, AI), and explains how to use the project template in [`docs/templates/project/`](templates/project/README.md).

It follows the master specification: §5 (repository structure), §7 (twelve documentation sections per project) and §13 (internal structure of each project). The master specification is private and is not reproduced here.

## 1. Structure

### 1.1 Repository root

```text
/
├── README.md                 navigation, official table of 5 projects, real links and status
├── 01-engineering-degree-project/
├── 02-…/ to 05-…/            one folder per project, named after its registry slug
├── docs/                     cross-project architecture, methodology, registry, conventions
│   ├── adr/                  architecture decision records
│   └── templates/project/    project template (§2)
├── assets/                   authorised cross-project material and diagrams (only when needed)
├── scripts/                  CI checks and validators, grouped by purpose
├── tests/                    tests for scripts/, mirroring its subfolders
├── .github/                  CI workflows and scanner rules
├── .gitignore, SECURITY.md   repository hygiene and security policy
└── LICENSE                   only for material the owner has the right to license
```

The index always has exactly five projects. `scripts/` and `tests/` hold the repository's own CI tooling, which is shared and not part of any project. No other top-level folder is added without a reviewed PR that updates this section.

### 1.2 Project folder

| Path | When | Content |
|---|---|---|
| `README.md` | Always | Case summary: problem, decision, result, individual contribution, evidence, demo status, links |
| `docs/01-…` to `docs/12-…` | Always | The twelve documentation sections (§3.2) |
| `assets/` | Only with figures | The project's own diagrams and screenshots, with an `assets/README.md` index giving source and alt text |
| `src/` | Only with code | Project code |
| `demo/` | Only with a demo | Demo code, or configuration and a link to the associated public repository |
| `data/` | Only with data | Real data only: public datasets or my own work without names, with a `README.md` giving source, licence, download date and every transformation |
| `tests/` | Only with code | Tests appropriate to the project; they run in CI |
| `.env.example` | Only with configuration | Documented variables with placeholder values; never real secrets |
| Dependency manifest | Only with code | The real file for the chosen stack (for example `requirements.txt` or `package.json` with its lockfile), with pinned versions |

### 1.3 No empty folders, no filler

- A folder exists only when it holds real content. Placeholder files (`.gitkeep`, `.keep`) do not count. CI enforces this (§5).
- Optional folders and files are created together with their first real content, never in advance.
- No dummy files to look more mature: no empty test suites, no `src/` with a stub, no manifest without code.
- A section that does not apply (for example `07-data-architecture.md` in a project without data) states that in one sentence and why. It is not padded.
- Dataset terms are documented in `data/README.md`, separately from the code licence.
- Code is not duplicated between projects or with an associated repository: link it instead.

## 2. Using the template

1. Check the project's `slug` in `projects.yaml`.
2. Copy `docs/templates/project/` to `<slug>/` at the repository root. Leave out `assets/` until the project has its first figure.
3. Replace every `{{...}}` placeholder and delete every `<!-- TEMPLATE: ... -->` comment. A file that still contains `{{` is not ready for review.
4. Add `src/`, `demo/`, `data/`, `tests/`, `.env.example` and the manifest only when there is real content for them (§1.2).
5. Set `repo_path` in `projects.yaml` to the slug.
6. Open a PR. The reviewer checks it against §3 and §4.

## 3. Naming

### 3.1 General rules

| Item | Rule | Example |
|---|---|---|
| Project folder | `NN-kebab-case`, where `NN` is the registry `order` and the whole name is the registry `slug` | `02-scada-operational-data-processing-toolkit` |
| Documentation sections | `docs/NN-kebab-case.md`, fixed numbers and names (§3.2) | `docs/10-business-impact.md` |
| Other Markdown files | lowercase `kebab-case.md`, no number | `docs/technical-analysis.md` |
| Index file of a folder | `README.md` (uppercase) | `assets/README.md` |
| Assets | lowercase `kebab-case`, descriptive, open formats (`.svg`, `.png`, `.csv`) | `cash-flow-sensitivity.svg` |
| Scripts | `snake_case.py`, grouped in `scripts/<purpose>/` | `scripts/ci/check_structure.py` |
| Tests | `test_<module>.py` in `tests/<purpose>/` | `tests/ci/test_structure.py` |
| ADRs | `docs/adr/ADR-NNN-kebab-title.md`, numbers never reused | `ADR-002-pyodide.md` |
| Branches | `<task-id>/<short-kebab-description>`, task ID in lowercase | `p02-004/project-template` |
| Commits | Conventional Commits, `type(scope): summary`, with the task ID (for example P02-004) in the summary or body | `docs(template): add project template (P02-004)` |

Office formats (`.xlsx`, `.xlsm`, `.docx`, `.pptx`, `.pdf`) are blocked by CI because private originals must never reach the repository. Any exception needs an ADR and an exact path in `.github/forbidden-files-exceptions.txt` (see ADR-003).

### 3.2 The twelve documentation sections

| File | Section |
|---|---|
| `docs/01-executive-summary.md` | Executive summary |
| `docs/02-business-context.md` | Business context |
| `docs/03-problem-statement.md` | Problem statement |
| `docs/04-requirements.md` | Requirements |
| `docs/05-methodology.md` | Methodology (including options, decision, assumptions and references) |
| `docs/06-system-architecture.md` | System architecture |
| `docs/07-data-architecture.md` | Data architecture |
| `docs/08-implementation.md` | Implementation |
| `docs/09-validation-and-testing.md` | Validation and testing |
| `docs/10-business-impact.md` | Business impact |
| `docs/11-live-demo.md` | Live demo, with explicit scope and limitations |
| `docs/12-lessons-learned.md` | Lessons learned |

Extra technical notes go in `docs/` without a number and are linked from the section they support.

## 4. Documentation rules

- **One claim, one label.** Each section starts with an evidence label: original work (what I built at the time), rebuilt on public data (the original method applied to a real public dataset) or today's improvement (what I would build now). The project README explains the labels.
- **No invented facts.** No experience, authorship, metric or result without evidence. If something was not measured, say so in `10-business-impact.md`.
- **Privacy and real data.** No original company files, names, figures or personal data. Every dataset is real: a public dataset cited with its source and licence, or my own work without names. No dataset is invented, generated or simulated.
- **Project status and demo status are different.** Both come from `projects.yaml`. `11-live-demo.md` shows the real demo status in words and has no link until the demo is live.
- **Links.** Use relative links inside the repository. Each section links to the previous and next section. Never link to a folder that does not exist.
- **Language.** File names and template headings are in English. The body text of each document may be Spanish or English, but uses one language throughout. Visitor-facing demo text is ES/EN.
- **Markdown.** Must pass `markdownlint-cli2` with the repository config. One H1 per file.
- **No agent documentation.** Internal process material (agent instructions, task tracking, private specifications) is never published.

## 5. Verification

The CI job `structure` runs `python3 scripts/ci/check_structure.py`:

| Rule | Check |
|---|---|
| S1 | No tracked folder contains only placeholder files |
| S2 | Every `NN-kebab-case` folder at the root has a `README.md` |
| S3 | `docs/templates/project/` contains the README, the twelve sections of §3.2 and the assets index |

Unit tests: `python3 -m unittest discover -s tests/ci`.

The PR reviewer checks the naming rules (§3) and documentation rules (§4). They are not automated yet, because the existing DEG folder predates them and a script would fail on it (see Open items).

## Design decisions

- **Template location: `docs/templates/project/`** rather than a new top-level `templates/` folder. The §5 root layout has no templates folder, and `docs/` is the place for cross-project material.
- **Plain folder copy** rather than a generator (cookiecutter or similar). There are exactly five projects and no new ones are allowed, so a generator would add a dependency for five uses.
- **Only the parts that always apply are in the template** (README and the twelve sections), plus an `assets/README.md` index to copy when the first figure is added. `src/`, `demo/`, `data/`, `tests/`, `.env.example` and the manifest depend on each project's stack, so they are described here, not shipped as stubs. This keeps the "no empty folders, no filler" rule true by construction.
- **Numbered section files** (`01-` to `12-`), so the reading order of the twelve sections is visible in any file listing and stays the same in every project.
- **Structure check in CI using only the Python standard library**, like the existing scanners. No new dependency.
- **Consequences:** every project starts with thirteen files to fill in (fourteen with figures). DEG does not follow these rules yet and needs its own migration task. Changes to this document go through a reviewed PR.

## Open items

1. **DEG migration (partly done).** Done: the old `docs/NN_Title.md` drafts are removed, because the twelve §3.2 sections replace them; `assets/` is removed, because it held only pointer files and no figures (§1.2, §1.3); `references/standars.md` is renamed `references/standards.md`. Still open: the folders outside §1.2 (`deliverables/`, `references/`). The migration must not move folders only for appearance: each change must fix a mismatch with §1.2 or §3.
2. **Root README "Repository Standards".** It still lists "Deliverables" and a six-part structure. It should point to this document. This belongs to the README owner's task.
3. **`.xlsm` for SCADA (closed).** The forbidden-files rule blocked `.xlsm`, a SCADA deliverable. [ADR-003](adr/ADR-003-scada-workbooks.md) allows three exact paths in the SCADA project, all generated by code. Its revision of 2026-12-18 adds one generated workbook in the BPA project.
