# Engineering Business Transformation Portfolio

**Paz Reumante** · Mining engineer working on operational data, process automation and applied AI.
Open to roles in Data Science, AI, Business Intelligence, Process Automation and Business Transformation.
[LinkedIn](https://www.linkedin.com/in/pazreumanteoyanedel/) · [GitHub](https://github.com/PazReumante) · [Español](README.es.md)

<!-- Pending owner decision: one line on professional experience (roles and years, at CV level). Company names stay out until decided. -->

## Start here

Five case studies drawn from my studies and professional work, each with runnable code and automated tests. Three worth opening first:

- **Applied AI:** to flag critical operational exceptions, a written rule set caught 35 of 45 with 57 alerts; a trained model caught the same 35 with 64 alerts, and a severity-only rule caught 39 but sent 195 to reviewers. I kept the rule set. [Results](05-applied-ai-for-business-operations/docs/results.md)
- **SCADA toolkit:** my 2018 Excel filter for a reverse-osmosis plant, recreated in Python and as a macro workbook, run on public seawater RO data, plus what I would add today: normalised indicators and a cleaning rule tested against 18 real cleanings. [2018 and today](02-scada-operational-data-processing-toolkit/docs/case-2018-then-and-now.md)
- **Operational and financial control:** the method I used in 2026 to split a shared workbook into an operational control and a financial control, with my original files published without company names, plus ten automatic checks on a real public log of 150,370 cases that find what the row-by-row control could not see. [What I found and did](03-real-estate-operations-optimisation/README.md#what-i-found-what-i-did-how-i-would-improve-it)

## Projects

| Project | Industry | Primary Focus | Status | Built so far |
|----------|----------|---------------|--------|--------------|
| [Engineering Degree Project](01-engineering-degree-project/README.md) | Mining | Technical and Economic Feasibility | In Progress | Twelve sections in EN and ES; feasibility engine prototype with tests |
| [SCADA Operational Data Processing Toolkit](02-scada-operational-data-processing-toolkit/README.md) | Water Treatment | Data Automation | In Progress | 2018 filter recreated in Python and a macro workbook, on public RO data, with normalised indicators and tests |
| [Real Estate Operations Optimisation](03-real-estate-operations-optimisation/README.md) | Real Estate | Business Operations | In Progress | My 2026 operational and financial control files without company names, and today's automatic checks on a public event log, with tests |
| [Business Process Automation](04-business-process-automation/README.md) | Multiple Industries | Process Improvement | In Progress | KPI dictionary, ETL and migration prototype, with tests |
| [Applied AI for Business Operations](05-applied-ai-for-business-operations/README.md) | Cross-Industry | Artificial Intelligence | Ongoing | Academic evidence and an exception-prioritisation prototype, with tests |

**Status** is the official status from [projects.yaml](projects.yaml), which always lists exactly these five projects. **Built so far** summarises the [What exists today](#what-exists-today) table. The SCADA toolkit runs on public plant data, with a synthetic file for its tests, and the Real Estate case runs on a public event log; the other prototypes run on synthetic data built for this portfolio.

---

## Overview

This repository documents engineering and business work from my studies and career. Each case starts from an operational problem and shows the reasoning behind it: what was observed, what was decided and how the result can be checked. The code and tests are there so that anyone can rerun the figures. No measured business result is claimed today; [What exists today](#what-exists-today) lists what each case does show.

The cases follow the path of my work:

**Engineering → Operations → Data Analytics → Process Improvement → Automation → Applied Artificial Intelligence**

Original records belong to the companies involved and stay confidential. Where a case needs data, it uses either the figures reported in its source study, public data or data built for this portfolio, and each case says which. Historical facts, reconstructions, prototypes and pending work are kept apart (see the evidence table below).

---

## How I work

I approach engineering as a way of understanding how a system behaves before changing it. In practice that means finding where an operation loses time, money or information, analysing the process behind it, and improving it so that decisions rest on data that can be checked. My goal is to bring engineering, business operations, data analytics and AI together into operational systems whose value can be measured.

```text
Understand
      ↓
Analyse
      ↓
Design
      ↓
Standardise
      ↓
Automate
      ↓
Measure
      ↓
Improve
```

The sequence starts from the business need, not from a tool. Automation comes after the process is understood and standardised, and every cycle ends in a measurement.

The principles behind the projects, and where each one shows:

- **Evidence before assumptions.** Every claim carries a label: historical, inspected artefact, reconstruction, simulation or prototype.
- **Standardisation before automation.** The BPA pipeline brings seven source layouts to one format before computing any KPI.
- **Simplicity before complexity.** In the applied AI case a trained model did not beat a written rule set, so the rule set stayed.
- **Reproducibility before demonstration.** Figures can be recomputed from the code and data in this repository; a demo is published only after it meets the [demo contract](docs/demo-contract.md).
- **Continuous improvement.** The SCADA case sets my 2018 filter beside what I would build today.
- **Maintainability by design.** Pinned dependencies, automated tests and CI checks on every change.
- **Ethical handling of business information.** No original company records, names or figures are published (see [Confidentiality](#confidentiality)).
- **Knowledge sharing.** The main documents are in English and Spanish, alongside a [developer guide](docs/developer-guide/README.md) and a [user manual](docs/user-manual/README.md).

---

## Repository Standards

Every project follows the same structure, defined in [conventions](docs/conventions.md): a README, twelve documentation sections from executive summary to lessons learned, and `src/`, `tests/` and `data/` only when there is real content for them. Today the Engineering Degree Project has the twelve sections; the other four are pending (see [What exists today](#what-exists-today)).

Each project will also have a live demo with explicit scope and limitations, published only once it meets the [demo contract](docs/demo-contract.md). No demo is live today.

---

## What exists today

Verified against the repository tree on 2026-12-14. Status labels: **historical (declared)**, **reconstruction**, **prototype**, **pending**. The official project status above is the declared baseline and is not evidence of code, tests or deployments.

| Statement | Evidence | State |
|---|---|---|
| DEG: degree seminar (Chile, 2018) documented with the twelve sections in EN and ES | [README](01-engineering-degree-project/README.md), [docs](01-engineering-degree-project/docs/), [ES](01-engineering-degree-project/docs/es/) | historical (declared) + reconstruction; drafts, review pending |
| DEG: unit-cost method and reference case re-derived | [Method](01-engineering-degree-project/docs/method.md) | reconstruction |
| DEG: feasibility engine (DEG-03): unit costs, NPV and sensitivity with tests | [Code and data](01-engineering-degree-project/README.md#code-and-data) | prototype (reference inputs from the method note); review pending |
| SCADA: synthetic plant data, generator and tests | [folder](02-scada-operational-data-processing-toolkit/), [data dictionary](02-scada-operational-data-processing-toolkit/docs/data-dictionary.md), [temporal contract](02-scada-operational-data-processing-toolkit/docs/temporal-contract.md) | prototype (synthetic data) |
| SCADA: exact-mode time filter in Python, CSV export and benchmark | [Filter](02-scada-operational-data-processing-toolkit/docs/filter.md), [benchmark](02-scada-operational-data-processing-toolkit/docs/benchmark.md) | reconstruction (synthetic data); review pending |
| SCADA: Excel/VBA filter rebuilt from scratch | [VBA modules and build steps](02-scada-operational-data-processing-toolkit/docs/excel-filter.md) | reconstruction; the `.xlsm` workbook is generated from the modules, self-test not yet run in desktop Excel |
| SCADA: 2018 filter and today's version on public RO data (NREL, ESWRT) | [2018 and today](02-scada-operational-data-processing-toolkit/docs/case-2018-then-and-now.md), [data sources](02-scada-operational-data-processing-toolkit/data/README.md) | historical (declared) for 2018; reconstruction and prototype for the code |
| SCADA: case study with twelve sections | none | pending |
| RE: my 2026 operational and financial control files (workbooks, presentations, manual, report) without company names, with real replacement data | [README](03-real-estate-operations-optimisation/README.md), [2026 version](03-real-estate-operations-optimisation/version-2026-excel-control/README.md), [data source](03-real-estate-operations-optimisation/data/idealista18/README.md) | inspected artefact (original files, names and case data replaced); review pending |
| RE: ten automatic checks across operations, finance and payments, with findings and tests | [Today's version](03-real-estate-operations-optimisation/version-today-control-checks/README.md) | prototype (public data); review pending |
| BPA: KPI dictionary for seven fictitious contracts, ETL, migration and KPI code with tests; anonymous recovery case | [KPI dictionary](04-business-process-automation/docs/kpi-dictionary.md), [ETL and migration](04-business-process-automation/docs/etl-migration.md), [recovery case](04-business-process-automation/docs/service-recovery-case.md) | simulation / prototype |
| AI: academic group project evidence (2024) | [Academic evidence](05-applied-ai-for-business-operations/docs/academic-evidence.md) | historical (declared); draft, review pending |
| AI: business case (exception prioritisation): synthetic dataset, rule baseline, model and evaluation | [Model card](05-applied-ai-for-business-operations/docs/model-card.md), [data card](05-applied-ai-for-business-operations/docs/data-card.md) | prototype (synthetic data); review pending |
| Case studies with twelve sections for SCADA, RE, BPA and AI | none | pending |
| A live demo for each project | none; every `demo_status` is not started in [projects.yaml](projects.yaml) | pending |
| Implementation documentation and business impact for every case | only where linked above; remaining sections are not written | pending |
| Measured business results | none claimed | pending |

---

## Documentation

- [Developer guide](docs/developer-guide/README.md) ([Español](docs/developer-guide/README.es.md)): setup, local CI checks, branch and pull request rules, the project registry and how to add content.
- [User manual](docs/user-manual/README.md) ([Español](docs/user-manual/README.es.md)): one section per project with the real status of its demo (none is published yet). Also see the [registry](docs/registry.md), [conventions](docs/conventions.md) and [demo contract](docs/demo-contract.md).

---

## Technical Areas

Areas of experience and interest. What each project shows today is listed in [What exists today](#what-exists-today).

### Engineering

- Mining Engineering
- Operations Engineering
- Industrial Processes
- Process Optimisation

### Data Analytics

- Operational Data Analysis
- KPI Development
- Dashboard Design
- Data Cleaning
- Data Standardisation

### Automation and Tools

- Microsoft Excel
- VBA
- Power Query
- Power BI
- Python
- SQL

### Business Operations

- Business Process Improvement
- Operational Excellence
- CRM Operations
- Business Documentation
- Standardisation

### Artificial Intelligence

Areas I am developing now:

- Machine Learning for Operational Processes
- AI-assisted Automation
- AI Agents
- Decision Support Systems

---

## Confidentiality

To protect previous employers, clients and business partners:

- Confidential information is never published.
- Demo and example datasets contain no confidential records: each holds the figures reported in a source study, public data or data built for this portfolio, and is labelled as such.
- Business-sensitive documentation is reconstructed, not reproduced.
- No proprietary operational information is disclosed.

The aim is to show how I approach engineering and business problems, and what that work produced, while keeping every confidentiality obligation.

---

## Continuous Development

New case studies and implementations will be added through reviewed pull requests; none is promised for a given date. The next areas I want to develop are data engineering, operational analytics, decision intelligence and AI agents.

---

## License

Licensing differs by material; the exact map is in [NOTICE.md](NOTICE.md).

- **Own code** (scripts, tests, demos, configuration): [MIT](LICENSE), © Paz Reumante.
- **Case-study texts, narrative documentation, figures and own datasets**: all rights reserved, © Paz Reumante ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)).
- **Third-party material cited** (survey authors, thesis co-author, standards): not licensed here; rights remain with their authors.

Security reports: see [SECURITY.md](SECURITY.md).

---

## Connect

- GitHub: [PazReumante](https://github.com/PazReumante)
- Website: frompaz.com (in development)