# {{Project title}}

<!-- TEMPLATE: copy this folder to NN-kebab-case/ (see docs/conventions.md), replace every {{...}} and delete every TEMPLATE comment. -->

{{Two or three sentences: who had the problem, in which industry, and what decision or task the work supported.}}

**Project ID:** {{DEG | SCADA | RE | BPA | AI}}  
**Role:** {{Your actual role, e.g. author, co-author, analyst. Cite co-authors.}}  
**Nature of the work:** {{historical | reconstruction | simulation | prototype}}. See [Evidence labels](#evidence-labels).  
**Status:** {{Same value as content_status in projects.yaml}}  
**Main evidence:** {{Link to the strongest document or artefact in this folder}}

## Problem and constraints

{{Summary of docs/problem-statement.md: the operational problem and the limits you worked within.}}

## Approach and decision

{{Summary of docs/solution-design.md: the options considered and why one was chosen.}}

## Result and validation

{{Summary of docs/business-impact.md. Only results that have evidence. Say what was measured, by whom, and what was not measured.}}

## How to review this case

Start with the [executive summary](deliverables/executive-summary.md), then read:

1. [Business context](docs/business-context.md)
2. [Problem statement](docs/problem-statement.md)
3. [Solution design](docs/solution-design.md)
4. [Implementation](docs/implementation.md)
5. [Business impact](docs/business-impact.md)
6. [Lessons learned](docs/lessons-learned.md)

Figures and diagrams are listed in [assets](assets/README.md).

<!-- TEMPLATE: add a "Live demo" section only when demo_status in projects.yaml is live. Until then, state the real status in words (demo contract DC-27). -->

## Evidence labels

Every claim in this case belongs to one of these categories. Each document says which one applies.

- **Historical (declared):** what happened, as stated by the author. No original artefact is published.
- **Inspected artefact:** an original artefact was reviewed; only an anonymised summary is published.
- **Reconstruction:** a new rebuild of a private or lost artefact, using synthetic data.
- **Simulation:** synthetic data and process that model the situation. No claim about the real system.
- **Prototype:** a new proposal that has not been used in operation.

## Confidentiality

No original company files, names, figures or personal data are published. Data in this folder is synthetic, generated from scratch, and labelled as such.
