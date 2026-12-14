# Engineering Business Transformation Portfolio

**Paz Reumante** · Mining engineer working on operational data, process automation and applied AI.
Open to roles in Data Science, AI, Business Intelligence, Process Automation and Business Transformation.
[LinkedIn](https://www.linkedin.com/in/pazreumanteoyanedel/) · [GitHub](https://github.com/PazReumante)

<!-- Pending owner decision: one line on professional experience (roles and years, at CV level). Company names stay out until decided. -->

## Start here

Five case studies built from the author's studies and professional experience, each with runnable code and automated tests. Three worth opening first:

- **Applied AI:** to flag critical operational exceptions, a simple rule set caught 35 of 45 with 57 alerts; a trained model caught the same 35 with 64, and a severity-only rule needed 195. The rule set was chosen. [Results](05-applied-ai-for-business-operations/docs/results.md)
- **SCADA toolkit:** my 2018 Excel filter for a reverse-osmosis plant, recreated in Python and as a macro workbook, run on public seawater RO data, plus what I would add today: normalised indicators and a cleaning rule tested against 18 real cleanings. [2018 and today](02-scada-operational-data-processing-toolkit/docs/case-2018-then-and-now.md)
- **Real estate operations:** a seven-state workflow and a cent-exact reconciliation of orders and invoices that turns each mismatch into a finding for a person. [How it works](03-real-estate-operations-optimisation/README.md#how-it-works)

## Projects

| Project | Industry | Primary Focus | Status | Built so far |
|----------|----------|---------------|--------|--------------|
| [Engineering Degree Project](01-engineering-degree-project/README.md) | Mining | Technical and Economic Feasibility | In Progress | Twelve sections in EN and ES; feasibility engine prototype with tests |
| [SCADA Operational Data Processing Toolkit](02-scada-operational-data-processing-toolkit/README.md) | Water Treatment | Data Automation | In Progress | 2018 filter recreated in Python and a macro workbook, on public RO data, with normalised indicators and tests |
| [Real Estate Operations Optimisation](03-real-estate-operations-optimisation/README.md) | Real Estate | Business Operations | In Progress | Data model and order/invoice reconciliation prototype, with tests |
| [Business Process Automation](04-business-process-automation/README.md) | Multiple Industries | Process Improvement | In Progress | KPI dictionary, ETL and migration prototype, with tests |
| [Applied AI for Business Operations](05-applied-ai-for-business-operations/README.md) | Cross-Industry | Artificial Intelligence | Ongoing | Academic evidence and an exception-prioritisation prototype, with tests |

**Status** is the official status from [projects.yaml](projects.yaml). **Built so far** summarises the [What exists today](#what-exists-today) table; all prototypes use synthetic data.

---

## Overview

This repository documents engineering and business transformation work drawn from my academic and professional career. Case studies are being built progressively; the status of each one is shown in the table above.

Rather than showcasing technologies in isolation, the goal of each project is to show how engineering thinking, structured problem-solving and data-driven decision-making can improve operational performance and standardise business processes. No measured business result is claimed anywhere in this repository today; see [What exists today](#what-exists-today).

The portfolio follows the evolution of my professional journey:

**Engineering → Operations → Data Analytics → Process Improvement → Automation → Applied Artificial Intelligence**

Original records belong to the companies involved and stay confidential. Where a case needs data, it uses either the figures reported in its source study or data built for this portfolio, and each case says which. Historical facts, reconstructions, prototypes and pending work are kept distinct (see the evidence table below).

---

## Professional Purpose

Engineering is more than a technical discipline—it is a structured way of understanding complex systems and improving how they operate.

My career focus is on identifying operational bottlenecks, analysing business processes and improving efficiency, standardisation and decision-making.

My professional goal is to integrate Engineering, Business Operations, Data Analytics and Artificial Intelligence to build intelligent operational systems that generate measurable business value.

---

## Engineering Approach

This is the working method behind the projects.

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

Technology is never the starting point.

Business needs are.

---

## Core Principles

These are the principles the projects are developed against:

- Engineering before technology.
- Business value before implementation.
- Evidence before assumptions.
- Standardisation before automation.
- Simplicity before complexity.
- Reproducibility before demonstration.
- Continuous improvement over one-time solutions.
- Maintainability by design.
- Ethical handling of business information.
- Knowledge sharing through professional documentation.

---

## Repository Standards

The target for every project is the same documentation framework, to ensure consistency and reproducibility. It is a requirement, not the current state: the twelve standard sections are defined in [conventions](docs/conventions.md) and only some projects have them (see [What exists today](#what-exists-today)).

```text
Project
│
├── README (EN) and README.es.md (ES)
├── docs/01-executive-summary … docs/12-lessons-learned
├── src/        code, when the project has code
├── tests/      automated tests
├── data/       synthetic or public data only
└── demo        (published under docs/demos/ when it exists)
```

Each case study is required to document:

- Business context
- Operational challenge
- Solution design
- Implementation process
- Business impact
- Engineering knowledge acquired
- Future improvement opportunities using Artificial Intelligence

Each project is also required to offer a live demo with explicit scope and limitations ([demo contract](docs/demo-contract.md)). No demo is live today.

---

## Portfolio Structure

Folders of the five official projects (the index always keeps exactly five entries):

```text
Engineering Business Transformation Portfolio
│
├── 01 Engineering Degree Project
├── 02 SCADA Operational Data Processing Toolkit
├── 03 Real Estate Operations Optimisation
├── 04 Business Process Automation
└── 05 Applied AI for Business Operations
```

---

## What exists today

Verified against the repository tree on 2026-12-14. Status labels: **historical (declared)**, **reconstruction**, **prototype**, **pending**. The official project status above is the declared baseline and is not evidence of code, tests or deployments.

| Statement | Evidence | State |
|---|---|---|
| DEG: degree seminar (Chile, 2018) documented with the twelve sections in EN and ES | [README](01-engineering-degree-project/README.md), [docs](01-engineering-degree-project/docs/), [ES](01-engineering-degree-project/docs/es/) | historical (declared) + reconstruction; drafts, pending QA |
| DEG: unit-cost method and reference case re-derived | [Method](01-engineering-degree-project/docs/method.md) | reconstruction |
| DEG: feasibility engine (DEG-03): unit costs, NPV and sensitivity with tests | [Code and data](01-engineering-degree-project/README.md#code-and-data) | prototype (synthetic inputs); pending QA |
| SCADA: synthetic plant data, generator and tests | [folder](02-scada-operational-data-processing-toolkit/), [data dictionary](02-scada-operational-data-processing-toolkit/docs/data-dictionary.md), [temporal contract](02-scada-operational-data-processing-toolkit/docs/temporal-contract.md) | prototype (synthetic data) |
| SCADA: exact-mode time filter in Python, CSV export and benchmark | [Filter](02-scada-operational-data-processing-toolkit/docs/filter.md), [benchmark](02-scada-operational-data-processing-toolkit/docs/benchmark.md) | reconstruction (synthetic data); pending QA |
| SCADA: Excel/VBA filter rebuilt from scratch | [VBA modules and build steps](02-scada-operational-data-processing-toolkit/docs/excel-filter.md) | reconstruction; the `.xlsm` workbook is generated from the modules, self-test not yet run in desktop Excel |
| SCADA: 2018 filter and today's version on public RO data (NREL, ESWRT) | [2018 and today](02-scada-operational-data-processing-toolkit/docs/case-2018-then-and-now.md), [data sources](02-scada-operational-data-processing-toolkit/data/README.md) | historical (declared) for 2018; reconstruction and prototype for the code |
| SCADA: case study with twelve sections | none | pending |
| RE: AS-IS/TO-BE, state machine, 16-entity data model and seeded synthetic dataset | [README](03-real-estate-operations-optimisation/README.md), [AS-IS/TO-BE](03-real-estate-operations-optimisation/docs/as-is-to-be.md), [data model](03-real-estate-operations-optimisation/docs/data-model.md) | prototype (AS-IS from an inspected internal procedure, anonymised) |
| RE: two-way order/invoice reconciliation (seven exception kinds, cent-exact) and operational KPIs | [Reconciliation and KPIs](03-real-estate-operations-optimisation/docs/reconciliation.md) | prototype (synthetic data); pending QA |
| BPA: KPI dictionary for seven fictitious contracts, ETL, migration and KPI code with tests; anonymous recovery case | [KPI dictionary](04-business-process-automation/docs/kpi-dictionary.md), [ETL and migration](04-business-process-automation/docs/etl-migration.md), [recovery case](04-business-process-automation/docs/service-recovery-case.md) | simulation / prototype |
| AI: academic group project evidence (2024) | [Academic evidence](05-applied-ai-for-business-operations/docs/academic-evidence.md) | historical (declared); draft, pending QA |
| AI: business case (exception prioritisation): synthetic dataset, rule baseline, model and evaluation | [Model card](05-applied-ai-for-business-operations/docs/model-card.md), [data card](05-applied-ai-for-business-operations/docs/data-card.md) | prototype (synthetic data); pending QA |
| Case studies with twelve sections for SCADA, RE, BPA and AI | none | pending |
| A live demo for each project | none; every `demo_status` is not started in [projects.yaml](projects.yaml) | pending |
| Implementation documentation and business impact for every case | only where linked above; remaining sections are not written | pending |
| Measured business results | none claimed | pending |

---

## Documentation

- [Developer guide](docs/developer-guide/README.md) ([Español](docs/developer-guide/README.es.md)): setup, local CI checks, branch and pull request rules, the project registry and how to add content.
- [User manual](docs/user-manual/README.md) ([Español](docs/user-manual/README.es.md)): one section per project with the honest status of its demo (none is published yet). Also see the [registry](docs/registry.md), [conventions](docs/conventions.md) and [demo contract](docs/demo-contract.md).

---

## Technical Areas

Areas of experience and interest. What each project evidences today is listed in [What exists today](#what-exists-today).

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

Current areas of development:

- AI-assisted Automation
- Intelligent Business Operations
- AI-powered Process Optimisation
- AI Agents
- Decision Support Systems

---

## Confidentiality

This portfolio follows strict confidentiality rules.

To protect previous employers, clients and business partners:

- Confidential information is never published.
- Demo and example datasets contain no confidential records: each is either the figures reported in a source study or data built for this portfolio, and is labelled as such.
- Business-sensitive documentation is reconstructed, not reproduced.
- No proprietary operational information is disclosed.

The purpose of this repository is to demonstrate engineering methodology, problem-solving capabilities and business impact while fully respecting confidentiality obligations.

---

## Continuous Development

This is a living portfolio.

New case studies and implementations are planned and will be added through reviewed pull requests; none is promised for a given date.

Possible future areas of development include:

- Artificial Intelligence
- Intelligent Automation
- Decision Intelligence
- Data Engineering
- AI Agents
- Operational Analytics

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