# Common demo contract

Status: proposed (P02-007, FRO-9). Owner: Software Architect. Reviewer: UX/UI Designer. Approval: Paz.

Every live demo of the five portfolio projects (DEG, SCADA, RE, BPA, AI) must satisfy this contract before its `demo_status` in `projects.yaml` can move to `in_review` or `live`. It turns the eight points of the master specification §11.6 into checks that QA can verify one by one.

The contract is stack-neutral on purpose. It does not choose a framework, hosting or runtime: those choices go through ADRs (for example ADR-002 for Pyodide). Where an ADR adds conditions for a demo that uses its technology, those conditions apply on top of this contract.

## How to use it

- Each requirement has a stable ID (`DC-NN`). IDs are never reused or renumbered; removing a requirement leaves its ID retired.
- Quality is non-compensatory: a demo passes only when **every applicable** requirement is PASS. There is no score or average.
- A requirement is N/A only where the "N/A allowed" column says so, and the justification must be written in the checklist. ES/EN, accessibility, privacy and honest status are never N/A.
- The demo owner self-checks (QG-03) and labels the result as a self-check. QA (QG-05) checks again independently and links evidence for each ID. A self-check is never counted as a QA PASS.
- A partial result is FAIL, not PASS.
- Copy the checklist in [Appendix A](#appendix-a-per-demo-checklist) into the demo's QA evidence (one copy per demo and per version checked).

## Requirements

Source column: the §11.6 point the requirement comes from (1 to 8, in the order of the specification).

### 1. Entry and navigation

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-01 | The demo can be opened from the project page (case study) and from the Live Lab on frompaz.com. | Follow both links on the deployed site; both open the same demo version. | URLs followed and the version shown (DC-25). | No |
| DC-02 | The demo has visible links back to its case study and to its public source code, and both resolve. | Click both links from inside the demo; there are no 404s and no private repositories. | Link targets and HTTP result, plus a note that the target is the right page. | No |

### 2. Problem, instructions, sample data, observable result

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-03 | A short problem statement (who has the problem, what decision or task it supports) is visible before or next to the interaction. | Read the first screen. | Screenshot or quoted text. | No |
| DC-04 | Interaction instructions say what to do and what result to expect. | A tester who has not seen the demo before follows only the instructions and reaches the result. | Tester note: steps followed and outcome. | No |
| DC-05 | A sample dataset loads by default or with one action. The visitor never has to upload anything to see the demo work. | Open the demo in a clean session and load the sample. | Steps and the result reached. | No |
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
| DC-15 | The demo states the limits of its model or process and of every metric it shows. A metric shown by the demo is computed on the demo data and is labelled as such. No historical result or result from a former employer is presented as a demo output. | Compare every number on screen with its source, and check the label and limitation text. | List of metrics with their source and the label shown. | No |
| DC-16 | Synthetic data is labelled as synthetic everywhere it appears: on screen, in exports, downloads and charts. | Export or download every output the demo offers and inspect it. | Files inspected and the label found in each. | No |

Artefact categories (from §11.6 and the common rules):

- **Historical product**: the original artefact, shown as it was. Rare in this portfolio, because originals are private.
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
| DC-21 | Sample data is generated from scratch by a versioned, deterministic generator (fixed seed) or is public data with a compatible licence. The provenance and licence are written next to the data. | Run the generator twice and compare outputs; read the provenance note. | Command, seed and hash of both runs. | No |
| DC-22 | The demo has documented install, run and test commands, and they work from a clean clone. | Fresh clone, then follow the README exactly. | Commands and output (exit code). | No |
| DC-23 | Automated tests cover at least: the rules and KPIs of the core logic (unit tests), a smoke test of the demo, the main flow end to end, the error and reset paths, and negative and boundary inputs. The tests run in CI. | Read the test list and the CI run for the version shown. | CI run link and the test list mapped to these categories. | No |
| DC-24 | The demo has its own acceptance criteria (specific to the project, in addition to this contract), written before QA starts. | Check that the criteria exist and that each has a PASS/FAIL result. | Link to the criteria and results. | No |

### 7. Honest availability

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-25 | The demo (or the page that links to it) shows: demo URL, repository URL, version (release tag or commit SHA of the deployed build), status, and date of the last check. | Read the values and compare the version with the deployed build and the repository. | Values shown and how they were confirmed. | No |
| DC-26 | Status and URLs match `projects.yaml`: `demo_url` is set if and only if `demo_status` is `live`. The site reads them from the registry instead of keeping its own copy. | Compare the page with `projects.yaml` at the deployed commit; the registry validator passes. | Validator output and the comparison. | No |
| DC-27 | When the demo is not available (not built yet, down, or withdrawn), the site shows the real status in words (for example "Demo in progress"), with no dead link, fake screenshot presented as live, or placeholder that pretends to work. | Check the project page of a demo that is not `live`. | Screenshot or text. | No |
| DC-28 | "Last checked" is the date a smoke check (DC-23) actually passed against the deployed demo. It is not a build date and does not claim uptime. | Compare the date with the smoke check record. | Smoke check record. | No |

Note on DC-25 and DC-28: `projects.yaml` schema v1 has `demo_status` and `demo_url` but no `version` or `last_checked` fields. Until the registry gains them (a schema change needs its own PR, a `schema_version` bump and Software Architect review, see `docs/registry.md`), the demo build provides the version and the smoke check record provides the date.

### 8. Secrets, private information and visitor data

| ID | Requirement | How QA verifies | Evidence | N/A allowed |
|---|---|---|---|---|
| DC-29 | No secrets in code, history, built assets or configuration. | The CI secret scan passes on the repository; also scan the built and deployed assets. | Scan output for the source and for the build. | No |
| DC-30 | No private information is shown or shipped: no original company files, names, figures, personal data or identifying metadata. Every dataset, screenshot, export and log is synthetic or public. | Run the CI forbidden-terms scan, inspect every downloadable artefact, and search the output for currency amounts, names and company identifiers. | Scan output and a list of the artefacts inspected. | No |
| DC-31 | No visitor data is sent to external services. By default, every request the demo makes goes to its own origin. Any third-party request (CDN, fonts, analytics, model API) needs an explicit decision documented in an ADR and approved by Paz, and is disclosed to the visitor. | Record every network request in browser devtools during the full flow, and list each origin contacted. | List of request origins, and for each third party the ADR that allows it. | No |
| DC-32 | Visitor input is processed in the browser session (or in an isolated session) and is not stored or logged. Logs never contain visitor input or private data. | Read the code paths for input handling and logging; repeat the flow and check that nothing persists after reset or reload. | Code references and the test result. | Only if the demo takes no visitor input (justify) |

Note on DC-31: loading a runtime from a public CDN (for example Pyodide from jsdelivr) is a third-party request. It exposes the visitor's IP address and user agent to that CDN. Self-hosting the pinned files on the demo's own origin satisfies DC-31 without an exception. See the ADR-002 review recorded in FRO-8.

## Traceability to §11.6

| §11.6 point | Requirements |
|---|---|
| 1. Entry from project page and Live Lab; links back to case and code | DC-01, DC-02 |
| 2. Problem, instructions, sample dataset, observable result; no credentials or personal data | DC-03 to DC-07 |
| 3. Loading, error, empty, reset; input limits and validation; no decorative controls | DC-08 to DC-13 |
| 4. Historical, reconstruction, simulation, prototype, operational; limits of model and metrics | DC-14 to DC-16 |
| 5. Responsive, keyboard, contrast, understandable text, ES/EN | DC-17 to DC-19 |
| 6. Versioned code, data, instructions, configuration; tests and acceptance criteria | DC-20 to DC-24 |
| 7. URL, repository, version, status, last check; real status when unavailable | DC-25 to DC-28 |
| 8. No secrets, no private information, no visitor data to external services without a decision | DC-29 to DC-32 |

Every §11.6 point maps to at least one requirement, and every requirement maps to exactly one point.

## Design decisions

- **Format: Markdown with stable IDs**, rather than a machine-readable file (YAML/JSON) checked by a script. Most checks need a human (reading text, keyboard testing, comparing outputs), so a schema would add tooling without removing manual work. Stable IDs still let QA evidence and future automation refer to each check. Revisit when a demo exists and some checks (DC-26, DC-29, DC-30, the network list for DC-31) can be scripted in CI.
- **One contract for all five demos**, rather than one per project. §11.6 is common by definition. Project-specific criteria go in DC-24, so they don't change the shared list.
- **No stack, hosting or tool is imposed.** Tools named in "How QA verifies" are examples of methods, not dependencies. The QA evidence records the tool and version actually used.
- **Consequences:** demos cost more upfront (ES/EN, states and accessibility from the first version). Registry schema v1 does not yet cover version and last-check date (see the note on DC-25 and DC-28). Any change to this contract is a PR reviewed by the Software Architect and approved by Paz. Changing a requirement means editing its text, not reusing its ID.

## Appendix A: per-demo checklist

Copy this block into the demo's QA evidence. Allowed results: `PASS`, `FAIL`, `N/A (justification)`, where N/A is only valid where the table above allows it. Fill in the evidence link for every line.

```text
Demo: <ID> — <title>          Version (tag/SHA): <...>          Date: <YYYY-MM-DD>
Checked by: <agent/role>      Type: self-check (QG-03) | QA (QG-05)

DC-01 [ ] entry from project page and Live Lab ........ evidence:
DC-02 [ ] links back to case study and code ........... evidence:
DC-03 [ ] problem statement ........................... evidence:
DC-04 [ ] interaction instructions .................... evidence:
DC-05 [ ] sample dataset, no upload needed ............ evidence:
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
DC-21 [ ] deterministic synthetic/public data ......... evidence:
DC-22 [ ] works from clean clone ...................... evidence:
DC-23 [ ] tests in CI ................................. evidence:
DC-24 [ ] project-specific acceptance criteria ........ evidence:
DC-25 [ ] URL, repo, version, status, last check ...... evidence:
DC-26 [ ] matches projects.yaml ....................... evidence:
DC-27 [ ] real status when unavailable ................ evidence:
DC-28 [ ] last check = real smoke check ............... evidence:
DC-29 [ ] no secrets (source and build) ............... evidence:
DC-30 [ ] no private information ...................... evidence:
DC-31 [ ] no third-party requests without ADR ......... evidence:
DC-32 [ ] visitor input not stored or logged .......... evidence:

Result: PASS only if every line is PASS or an allowed N/A.
```
