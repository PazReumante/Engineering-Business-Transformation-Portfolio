# User manual

Spanish version: [README.es.md](README.es.md).

This manual is for people who want to explore the portfolio: read a case study, run a demo and check the evidence behind it. It has one section per project. **No demo is published yet.** Each section states the real status of its project and demo, and says what you will be able to do once the demo exists. The usage sections are completed as each demo is released; until then they say so instead of describing features that do not exist.

The status values below come from [`projects.yaml`](../../projects.yaml), the single source of truth (reviewed 2026-12-10). If this manual and `projects.yaml` ever disagree, `projects.yaml` is right.

## Status at a glance

| Project | Project status | Demo status | Published case | Quality gate |
|---|---|---|---|---|
| [DEG: Engineering Degree Project](#deg-engineering-degree-project) | in progress | not started | no | not started |
| [SCADA: Operational Data Processing Toolkit](#scada-operational-data-processing-toolkit) | in progress | not started | no | not started |
| [RE: Real Estate Operations Optimisation](#re-real-estate-operations-optimisation) | in progress | not started | no | not started |
| [BPA: Business Process Automation](#bpa-business-process-automation) | in progress | not started | no | not started |
| [AI: Applied AI for Business Operations](#ai-applied-ai-for-business-operations) | ongoing | not started | no | not started |

## How to read the portfolio

- Each project folder has a `README.md` with its case summary and links to its documents.
- Every claim is labelled as **original work**, **rebuilt on public data** or **today's improvement**.
- Every dataset in the repository is real: public, with its source and licence, or my own work without names. Private originals are never published.
- A demo is only released after it passes every applicable requirement of the [demo contract](../demo-contract.md). The demo will be reached from its project in this repository and will link back to its case study and source code. It will need no login, no personal data and no upload: it loads a sample of the case's real data.

## DEG: Engineering Degree Project

- **Status:** project in progress. Demo not started. Case not published.
- **What exists today:** the case of a 2018 academic feasibility study, with its twelve documentation sections in English and Spanish, and a technical note, a workflow description, field-evidence notes and a method note in Spanish. The DEG-03 engine reproduces the study's unit costs and the first-year cash flow from the thesis tables (NPV CLP 37,067,071, IRR 174 %), and adds a sales sensitivity. Start at [the project README](../../01-engineering-degree-project/README.md).
- **What you will be able to do once the demo exists:** not yet defined: the repository defines no demo scope for this project. The result of the study is an academic projection; the documentation does not confirm that the proposal was carried out.
- **Usage instructions:** to be written when a demo exists.

## SCADA: Operational Data Processing Toolkit

- **Status:** project in progress. Demo not started. Case not published.
- **What exists today:** the 2018 filter recreated as an Excel macro workbook and in Python, a web analyzer with normalised indicators, public reverse-osmosis data (NREL, ESWRT), a data dictionary and a test suite. See [the project README](../../02-scada-operational-data-processing-toolkit/README.md). The web analyzer runs locally from the project folder; no demo is published yet.
- **What you will be able to do once the demo exists:** not yet defined: the repository defines no demo scope for this project.
- **Usage instructions:** to be written when a demo exists. To run the existing tests, see the [developer guide](../developer-guide/README.md#project-tests).

## RE: Real Estate Operations Optimisation

- **Status:** project in progress. Demo not started. Case not published.
- **What exists today:** my 2026 operational and financial control files without company names (two workbooks, two presentations, the manual and a report), and ten automatic checks on a public event log of road traffic fines that produce a findings file. The files open in Excel, PowerPoint or Word, and GitHub previews the manual; the checks run from the command line. See [the project README](../../03-real-estate-operations-optimisation/README.md).
- **What you will be able to do once the demo exists:** not yet defined. No demo is live.
- **Usage instructions:** to be written when a demo exists.

## BPA: Business Process Automation

- **Status:** project in progress. Demo not started. Case not published.
- **What exists today:** a KPI dictionary for plant compliance and safety, and the ETL, migration and KPI code that computes it from public EPA and OSHA records, with automated tests. See [the project README](../../04-business-process-automation/README.md).
- **What you will be able to do once the demo exists:** not yet defined. The dictionary is meant to let every figure of a later demo be recomputed by hand.
- **Usage instructions:** to be written when a demo exists.

## AI: Applied AI for Business Operations

- **Status:** project ongoing. Demo not started. Case not published.
- **What exists today:** one document of academic evidence about a 2024 group project, and a business case on a public log of road traffic fines: a rule and a model that order unpaid fines for follow-up, with code, tests and results. The demo is not written yet. See [the project README](../../05-applied-ai-for-business-operations/README.md).
- **What you will be able to do once the demo exists:** see the follow-up list for a year of real fines, with the reason for each position, and compare the rule with the model.
- **Usage instructions:** to be written when a demo exists.

## Out of scope for the current stage

The portfolio has exactly these five projects. There is no personal-website integration, chatbot or career-matching feature at this stage, and this manual does not describe any.
