# Common demo contract

Status: proposed (P02-007, FRO-9; corrected in P02-007b, FRO-17, after QA FRO-13; corrected again in FRO-9 after QA defect D-FRO9-01). Owner: Software Architect. Reviewer: QA. Approval: Paz.

Every demo of the five portfolio projects (DEG, SCADA, RE, BPA, AI) must satisfy this contract before its `demo_status` in `projects.yaml` can move to `in_review` or `live`. It turns the eight points of the master specification §11.6 into checks that QA can verify one by one.

The contract is stack-neutral on purpose. It does not choose a framework, hosting or runtime: those choices go through ADRs (for example ADR-002 for Pyodide). Where an ADR adds conditions for a demo that uses its technology, those conditions apply on top of this contract.

## Scope of this stage

This contract applies to the current stage: demos that live with their project in the public repository. **There is no integration with the personal website (frompaz.com) in this stage.** A demo is reached from its project in the repository, and it links back to its case study and to its source code. Nothing in this contract requires the website to link to, embed or read data from a demo.

Website integration (entry from a Live Lab, the website reading `projects.yaml`) is a later stage. It is listed in [Later stage (not evaluated now)](#later-stage-not-evaluated-now) only so it is not forgotten. Those items are not requirements, have no `DC-NN` ID, do not appear in the checklist and are never evaluated in this stage. Activating them needs a PR to this contract, reviewed by the Software Architect and approved by Paz.

## How to use it

- Each requirement has a stable ID (`DC-NN`). IDs are never reused or renumbered; removing a requirement leaves its ID retired.
- Quality is non-compensatory: a demo is accepted only when **every applicable** requirement is PASS. There is no score or average.
- A requirement is N/A only where the "N/A allowed" column says so, and the justification must be written in the checklist. ES/EN, accessibility, privacy, synthetic data and honest status are never N/A.
- The demo owner self-checks (QG-03) and labels the result as a self-check. QA (QG-05) checks again independently and links evidence for each ID. A self-check is never counted as a QA PASS.
- Copy the checklist in [Appendix A](#appendix-a-per-demo-checklist) into the demo's QA evidence (one copy per demo and per version checked).

### Verification results

Each requirement gets exactly one of these four results:

| Result | Meaning | Effect on acceptance |
|---|---|---|
| `PASS` | The check was run and the requirement is fully met, with evidence linked. | Counts towards acceptance. |
| `FAIL` | The check was run and the requirement is not met, or only partly met. A partial result is FAIL, never PASS. | Blocks acceptance. Needs a defect and a correction. |
| `NOT VERIFIED` | The check could not be run to a verdict (for example: environment, permission, tool or dependency unavailable, deployed build not reachable). It says nothing about whether the demo meets the requirement. | Blocks acceptance. Needs the reason, the owner and the action to complete the check. |
| `N/A` | The requirement does not apply, only where the table allows it, with a written justification. | Leaves the denominator only when allowed and justified. |

Rules for the results:

- `NOT VERIFIED` is never counted as PASS and never turned into N/A to reach acceptance. It stays in the denominator until the check is run and gives PASS or FAIL.
- Overall result of a checklist: **FAIL** if any line is FAIL; otherwise **NOT VERIFIED** if any line is NOT VERIFIED; otherwise **PASS** (every line PASS or allowed N/A).
- The summary always states the denominator: number of requirements, and how many are PASS, FAIL, NOT VERIFIED and N/A.

## Requirements

Source column: the §11.6 point the requirement comes from (1 to 8, in the order of the specification).

### 1. Entry and navigation

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-01 | The demo can be opened from its project in the public repository: the project README links to the demo (or to its run instructions while it is not deployed). No website entry point is required in this stage. | Follow the link from the project README; it opens the demo version shown (DC-25) or its run instructions. | Link followed and the version shown. | No |
| DC-02 | The demo has visible links back to its case study and to its public source code, and both resolve. | Click both links from inside the demo; there are no 404s and no private repositories. | Link targets and HTTP result, plus a note that the target is the right page. | No |

### 2. Problem, instructions, sample data, observable result

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-03 | A short problem statement (who has the problem, what decision or task it supports) is visible before or next to the interaction. | Read the first screen. | Screenshot or quoted text. | No |
| DC-04 | Interaction instructions say what to do and what result to expect. | A tester who has not seen the demo before follows only the instructions and reaches the result. | Tester note: steps followed and outcome. | No |
| DC-05 | A synthetic sample dataset (DC-21) loads by default or with one action. The visitor never has to upload anything to see the demo work. | Open the demo in a clean session and load the sample. | Steps and the result reached. | No |
| DC-06 | The demo produces an observable, checkable result from the sample (table, chart, decision, report), not just a decorative screen. | Run the main flow on the sample and compare the output with the expected result recorded in the demo's tests or fixture. | Expected vs. obtained output. | No |
| DC-07 | The demo works without business credentials, logins or personal data. | Run the full flow in a private window with no accounts. | Note confirming no login was requested. | No |

### 3. States, limits and validation

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-08 | **Loading** state: any operation that can take more than about 1 s shows progress or a busy indicator, and the controls cannot be triggered twice. | Throttle the network or CPU in browser devtools and trigger the slowest operation. | Screenshot or recording, plus the throttling profile used. | Only if no operation can be slow (justify) |
| DC-09 | **Error** state: invalid input or a failed operation shows a message in plain language that says what went wrong and how to recover. There are no raw stack traces and no blank screens. | Feed invalid input from the negative test list (DC-11) and force a failure (for example, block a required asset). | Message text for each case. | No |
| DC-10 | **Empty** state: with no data (or after everything is filtered out), the demo explains why nothing is shown and what to do next. | Clear or filter all data. | Screenshot or text. | Only if empty data is impossible by design (justify) |
| DC-11 | Input limits are documented and enforced: type, range, size, number of rows and file format, where they apply. Inputs beyond the limits are rejected with a DC-09 message. | Try the boundary values and the values just outside them for every input. | Table of input, limit, value tried and result. | Only if the demo takes no visitor input (justify) |
| DC-12 | **Reset**: one visible control restores the default sample and initial state without reloading the page. | Change the state, press reset and compare with the initial state. | Before and after state. | No |
| DC-13 | No decorative controls: every visible button, input and control does something. | Use every control once. | List of controls and their effect. | No |

### 4. Nature of the artefact and its limits

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-14 | The demo labels what it is, using exactly one of the categories below. The label is visible on the demo itself, not only in the case study. | Read the demo page. | Label text. | No |
| DC-15 | The demo states the limits of its model or process and of every metric it shows. A metric shown by the demo is computed on the synthetic demo data and is labelled as such. No historical result or result from a former employer is presented as a demo output. | Compare every number on screen with its source, and check the label and limitation text. | List of metrics with their source and the label shown. | No |
| DC-16 | Synthetic data is labelled as synthetic everywhere it appears: on screen, in exports, downloads and charts. | Export or download every output the demo offers and inspect it. | Files inspected and the label found in each. | No |

Artefact categories (from §11.6 and the common rules):

- **Historical product**: the original artefact, shown as it was. Not expected at launch: originals are private, and demo data must be synthetic (DC-21), so a launch demo can at most describe a historical product in its case study.
- **Reconstruction**: a new rebuild of a lost or private artefact, from declared requirements, using synthetic data.
- **Simulation**: synthetic data and process that model a situation; no claim about the real system.
- **Prototype**: a new proposal that has not been used in operation.
- **Operational application**: in real use. Only with evidence of that use; none is expected at launch.

### 5. Responsive, accessible, bilingual

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-17 | Responsive: the main flow is usable at 360 px, 768 px and 1280 px wide, with no horizontal scrolling of the page (wide tables may scroll inside their own container). | Browser devtools device emulation at the three widths; run the main flow at each. | Screenshots at the three widths. | No |
| DC-18 | Keyboard and accessibility, with WCAG 2.2 AA as the target: every control can be reached and operated by keyboard in a logical order, focus is always visible, there are no keyboard traps, text contrast is at least 4.5:1 (3:1 for large text and UI components), controls have accessible names, and charts have a text or table alternative. | Do the full flow with keyboard only; run a contrast check and an automated accessibility check, then review findings manually. | Tool and version used, findings and how each was resolved. Automated checks support the evidence; they do not replace the manual check. | No |
| DC-19 | ES/EN: all visitor-facing text (instructions, labels, messages, states, limits) exists in Spanish and English, the visitor can switch language, and the switch keeps the current state or resets it explicitly. Text is plain and understandable for a non-specialist. | Switch language on every screen and state (including error and empty); look for untranslated strings. | List of strings checked per state. | No |

### 6. Versioning, tests and acceptance criteria

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-20 | Code, sample data, run instructions and configuration are versioned in a public repository. Runtime and dependencies are pinned. Configuration is documented (for example `.env.example`) with no real values. | Inspect the repository at the version shown by the demo. | Commit SHA and file paths. | No |
| DC-21 | Demo data is **100 % synthetic, generated from scratch** by a versioned, deterministic generator with a fixed seed, kept in the repository. No dataset is real, public, sampled, derived or anonymised from real records. Public literature (standards, textbooks, papers) may inform parameter ranges and is cited as a reference, but no records are copied from it. A data note next to the data states: generator, seed, parameters and the source of each parameter range. | Run the generator twice from a clean clone and compare outputs byte for byte; read the data note; check that every dataset the demo loads comes from the generator. | Command, seed, hash of both runs and list of datasets loaded. | No |
| DC-22 | The demo has documented install, run and test commands, and they work from a clean clone. | Fresh clone, then follow the README exactly. | Commands and output (exit code). | No |
| DC-23 | Automated tests cover at least: the rules and KPIs of the core logic (unit tests), a smoke test of the demo, the main flow end to end, the error and reset paths, and negative and boundary inputs. The tests run in CI. | Read the test list and the CI run for the version shown. | CI run link and the test list mapped to these categories. | No |
| DC-24 | The demo has its own acceptance criteria (specific to the project, in addition to this contract), written before QA starts. | Check that the criteria exist and that each has a PASS, FAIL, NOT VERIFIED or N/A result. | Link to the criteria and results. | No |

### 7. Honest availability

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-25 | The demo, and the project README that links to it, show: demo URL, repository URL, version (release tag or commit SHA of the deployed build), status, and date of the last check. For a demo that is not deployed (allowed by DC-01), see [Demos not deployed yet](#demos-not-deployed-yet): the demo URL is replaced by the words "not deployed" and the version is the commit SHA that was checked. | Read the values and compare the version with the deployed build (or, if not deployed, with the commit checked) and the repository. | Values shown and how they were confirmed. | No |
| DC-26 | Status and URLs shown in the project README match `projects.yaml`: `demo_url` is set if and only if `demo_status` is `live`, and the registry validator passes. | Compare the project README with `projects.yaml` at the same commit; run the registry validator. | Validator output and the comparison. | No |
| DC-27 | When the demo is not available (not built yet, down, or withdrawn), the project README shows the real status in words (for example "Demo in progress"), with no dead link, fake screenshot presented as live, or placeholder that pretends to work. | Check the project README of a demo that is not `live`. | Screenshot or text. | No |
| DC-28 | "Last checked" is the date a smoke check (DC-23) actually passed against the deployed demo, or, for a demo not deployed yet, against a local build of the version shown, labelled "local build". It is not a build date and does not claim uptime. If no smoke check has passed, the value is "not checked yet", never an estimated date. | Compare the date and its label with the smoke check record (CI run or QA evidence) for that version. | Smoke check record: date, version, target (deployed URL or local build) and result. | No |

Note on DC-25 and DC-28: `projects.yaml` schema v1 has `demo_status` and `demo_url` but no `version` or `last_checked` fields. Until the registry gains them (a schema change needs its own PR, a `schema_version` bump and Software Architect review, see `docs/registry.md`), the demo build provides the version and the smoke check record provides the date.

#### Demos not deployed yet

DC-01 allows a demo that is reached through run instructions instead of a URL. For such a demo, DC-25 to DC-28 are still evaluated (never N/A), with these values. Nothing is invented: a value that does not exist yet is written in words.

| Field | Deployed demo | Demo not deployed yet |
|---|---|---|
| Demo URL | The deployed URL, equal to `demo_url` in `projects.yaml`. | The words "not deployed" and a link to the run instructions. No URL, no placeholder link. |
| Version | Release tag or commit SHA of the deployed build. | Commit SHA of the repository version that was checked. |
| Status | `demo_status` from `projects.yaml`. | `demo_status` from `projects.yaml`; it cannot be `live` (DC-26 already requires `demo_url` for `live`). |
| Last checked | Date a smoke check passed against the deployed URL. | Date a smoke check passed against a local build of that SHA, labelled "local build"; or "not checked yet". |

A demo that is not deployed can reach `in_review` with these values. It cannot become `live` until it is deployed and DC-25 and DC-28 pass again with the deployed values.

### 8. Secrets, private information and visitor data

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-29 | No secrets in code, git history, built assets or configuration. | Three scans, each with its own evidence: (1) **source**: `python3 scripts/ci/scan_secrets.py` on the version shown (tracked files only); (2) **history**: `python3 scripts/ci/scan_secrets.py --history` on a clone with full history (`git clone` without `--depth`, or `git fetch --unshallow`), which scans every line added in every commit reachable from all refs (`--all`), so secrets that were committed and later deleted are found; (3) **build**: a secret scan of the built assets, and of the deployed assets if the demo is deployed. The CI `secrets-scan` job runs (1) and (2) on every PR and on `main`. If a scan cannot be run, that part is NOT VERIFIED, never PASS. | For each of the three scans: command or tool and its version, the target (commit SHA; for history, the revisions scanned and the commit count printed; for build, the build artefact or URL), and the summary line with the number of findings. | No |
| DC-30 | No private information is shown or shipped: no original company files, figures, personal data or identifying metadata, and no names of employers, clients, mines, financial entities or third persons (use generic descriptors, for example "multinational water services company"). Every dataset, screenshot, export and log comes from the synthetic generator (DC-21). | Run the CI forbidden-terms scan, inspect every downloadable artefact, and search the output for currency amounts, names and company identifiers. | Scan output and a list of the artefacts inspected. | No |
| DC-31 | No visitor data is sent to external services. By default, every request the demo makes goes to its own origin. Any third-party request (CDN, fonts, analytics, model API) needs an explicit decision documented in an ADR and approved by Paz, and is disclosed to the visitor. | Record every network request in browser devtools during the full flow, and list each origin contacted. | List of request origins, and for each third party the ADR that allows it. | No |
| DC-32 | Visitor input is processed in the browser session (or in an isolated session) and is not stored or logged. Logs never contain visitor input or private data. | Read the code paths for input handling and logging; repeat the flow and check that nothing persists after reset or reload. | Code references and the test result. | Only if the demo takes no visitor input (justify) |

Note on DC-31: loading a runtime from a public CDN (for example Pyodide from jsdelivr) is a third-party request. It exposes the visitor's IP address and user agent to that CDN. Self-hosting the pinned files on the demo's own origin satisfies DC-31 without an exception. See the ADR-002 review recorded in FRO-8.

## Traceability to §11.6

| §11.6 point | Requirements |
|---|---|
| 1. Entry to the demo; links back to case and code | DC-01, DC-02 (website entry deferred, see below) |
| 2. Problem, instructions, sample dataset, observable result; no credentials or personal data | DC-03 to DC-07 |
| 3. Loading, error, empty, reset; input limits and validation; no decorative controls | DC-08 to DC-13 |
| 4. Historical, reconstruction, simulation, prototype, operational; limits of model and metrics | DC-14 to DC-16 |
| 5. Responsive, keyboard, contrast, understandable text, ES/EN | DC-17 to DC-19 |
| 6. Versioned code, data, instructions, configuration; tests and acceptance criteria | DC-20 to DC-24 |
| 7. URL, repository, version, status, last check; real status when unavailable | DC-25 to DC-28 |
| 8. No secrets, no private information, no visitor data to external services without a decision | DC-29 to DC-32 |

Every §11.6 point maps to at least one requirement, and every requirement maps to exactly one point.

## Later stage (not evaluated now)

Listed so they are not lost. They are **not** requirements of this stage, are not in the checklist and must not be marked PASS, FAIL, NOT VERIFIED or N/A.

- Entry to each demo from a Live Lab on the personal website (frompaz.com).
- The website reads demo status and URLs from `projects.yaml` instead of keeping its own copy, and shows the real status of demos that are not `live`.

They become requirements only through a PR to this contract (new `DC-NN` IDs), reviewed by the Software Architect and approved by Paz.

## Design decisions

- **Format: Markdown with stable IDs**, rather than a machine-readable file (YAML/JSON) checked by a script. Most checks need a human (reading text, keyboard testing, comparing outputs), so a schema would add tooling without removing manual work. Stable IDs still let QA evidence and future automation refer to each check. Revisit when a demo exists and some checks (DC-26, DC-29, DC-30, the network list for DC-31) can be scripted in CI.
- **One contract for all five demos**, rather than one per project. §11.6 is common by definition. Project-specific criteria go in DC-24, so they don't change the shared list.
- **No stack, hosting or tool is imposed.** Tools named in "How QA verifies" are examples of methods, not dependencies. The QA evidence records the tool and version actually used.
- **Website integration deferred (FRO-17, defect D-13-03).** Alternatives considered: (a) keep website entry as a requirement with N/A allowed: rejected, because it invites an N/A on every demo and blurs what this stage requires; (b) keep it in the checklist marked "deferred": rejected, because it adds a fifth result that is not PASS, FAIL, NOT VERIFIED or N/A; (c) chosen: rewrite DC-01, DC-25 to DC-27 against the project README and list the website items outside the requirements. Consequence: adding the website later is a contract change with new IDs, not a reinterpretation of existing ones. Verification: no `DC-NN` requirement or checklist line requires the website.
- **NOT VERIFIED as a fourth result (FRO-17, defect D-13-04).** Alternatives considered: (a) record an unrunnable check as FAIL: rejected, because it claims a defect that was not observed; (b) leave the line blank: rejected, because a blank is easy to read as PASS. Consequence: a demo whose checks cannot all be run is not accepted, and the blocker is visible with owner and action. Verification: the result table, the overall-result rule and the checklist all list the four results.
- **Demo data only synthetic (FRO-17, defect D-13-05).** Alternatives considered: (a) allow public datasets with a compatible licence: rejected, because the portfolio rules require 100 % synthetic demo data, and public datasets can carry real names, sites or figures that conflict with the privacy rule; (b) anonymised real data: rejected for the same reason and because anonymisation is hard to prove. Consequence: each demo needs a generator and a data note that cites where its parameter ranges come from. Verification: DC-21 and DC-30 allow no data source other than the generator.
- **DC-29 history check made explicit (FRO-9, defect D-FRO9-01).** DC-29 required "no secrets in history" but its method and evidence only covered the source and the build, and the existing scanner reads `git ls-files` (current tree only). Alternatives considered: (a) drop "history" from the requirement: rejected, because a secret committed and later deleted is still public in the git history; (b) require an external scanner (for example gitleaks): rejected for now, because it adds a dependency and a pinned binary to CI for a check that the existing standard-library scanner can do with the same patterns; it can be added later through an ADR if the pattern list proves too narrow; (c) chosen: add `--history` to `scripts/ci/scan_secrets.py` and run it in CI with full history. Consequence: CI checks out the full history in the `secrets-scan` job; the scanner uses the same high-confidence patterns as the source scan, so it does not replace GitHub secret scanning. Verification: `python3 -m unittest discover -s tests/ci` includes a test where a secret is committed and then deleted, and the history scan finds it while the source scan does not.
- **Demos not deployed yet (FRO-9, QA observation on DC-25 and DC-28).** DC-01 allows a demo without a URL, but DC-25 and DC-28 were written only for deployed demos. Alternatives considered: (a) allow N/A for DC-25 and DC-28: rejected, because honest status must never be N/A; (b) chosen: define the values for a demo that is not deployed (see [Demos not deployed yet](#demos-not-deployed-yet)), with words instead of invented URLs or dates. Verification: no row of that table asks for a value that does not exist before deployment.
- **Preventive measure (D-FRO9-01).** When a requirement lists several objects (for example "code, history, built assets or configuration"), the "How QA verifies" and "Evidence" columns must name a check for each object, and the checklist line names them too. The Software Architect applies this check to every new or changed requirement before opening the PR, and the reviewer repeats it.
- **Consequences:** demos cost more upfront (ES/EN, states, accessibility and a data generator from the first version). Registry schema v1 does not yet cover version and last-check date (see the note on DC-25 and DC-28). Any change to this contract is a PR reviewed by the Software Architect and approved by Paz. Changing a requirement means editing its text, not reusing its ID.

## Appendix A: per-demo checklist

Copy this block into the demo's QA evidence. Allowed results: `PASS`, `FAIL`, `NOT VERIFIED (reason, owner, action)`, `N/A (justification)`, where N/A is only valid where the table above allows it. Fill in the evidence link for every line.

```text
Demo: <ID> — <title>          Version (tag/SHA): <...>          Date: <YYYY-MM-DD>
Checked by: <agent/role>      Type: self-check (QG-03) | QA (QG-05)

DC-01 [ ] entry from project README ................... evidence:
DC-02 [ ] links back to case study and code ........... evidence:
DC-03 [ ] problem statement ........................... evidence:
DC-04 [ ] interaction instructions .................... evidence:
DC-05 [ ] synthetic sample, no upload needed .......... evidence:
DC-06 [ ] observable, checkable result ................ evidence:
DC-07 [ ] no credentials or personal data ............. evidence:
DC-08 [ ] loading state ............................... evidence:
DC-09 [ ] error state ................................. evidence:
DC-10 [ ] empty state ................................. evidence:
DC-11 [ ] input limits and validation ................. evidence:
DC-12 [ ] reset to sample ............................. evidence:
DC-13 [ ] no decorative controls ...................... evidence:
DC-14 [ ] artefact category label ..................... evidence:
DC-15 [ ] model and metric limits ..................... evidence:
DC-16 [ ] synthetic data labelled everywhere .......... evidence:
DC-17 [ ] responsive 360/768/1280 ..................... evidence:
DC-18 [ ] keyboard, focus, contrast, names ............ evidence:
DC-19 [ ] ES/EN complete .............................. evidence:
DC-20 [ ] versioned and pinned ........................ evidence:
DC-21 [ ] 100 % synthetic, deterministic generator .... evidence:
DC-22 [ ] works from clean clone ...................... evidence:
DC-23 [ ] tests in CI ................................. evidence:
DC-24 [ ] project-specific acceptance criteria ........ evidence:
DC-25 [ ] URL, repo, version, status, last check ...... evidence:
DC-26 [ ] README matches projects.yaml ................ evidence:
DC-27 [ ] real status when unavailable ................ evidence:
DC-28 [ ] last check = real smoke check ............... evidence:
DC-29 [ ] no secrets: source / history / build ........ evidence:
DC-30 [ ] no private information ...................... evidence:
DC-31 [ ] no third-party requests without ADR ......... evidence:
DC-32 [ ] visitor input not stored or logged .......... evidence:

Denominator: 32   PASS: __   FAIL: __   NOT VERIFIED: __   N/A: __
Result: FAIL if any line is FAIL; otherwise NOT VERIFIED if any line is
NOT VERIFIED; otherwise PASS (every line PASS or allowed N/A).
```
