# Technical and Economic Feasibility in Small-Scale Copper Mining

Degree seminar in Mining Engineering carried out in Chile in 2018. The team studied whether a vein-type copper-oxide deposit could be mined at small scale after earlier attempts did not succeed. The proposal integrated geological and geotechnical characterisation, mine planning, an economic evaluation and a closure plan.

**Project ID:** DEG  
**Individual contribution:** co-author of the degree seminar; the co-author is cited without a name and the share of work is not declared.  
**Nature of the work:** historical (declared) study, documented through inspected artefacts and a documentary reconstruction. The DEG-03 engine is a prototype that reproduces the study's unit costs (8,487.73 CLP/t) within the method's tolerances. See [Evidence labels](#evidence-labels).  
**Project status:** In Progress  
**Demo:** not started. No demo is live. See [Live demo](docs/11-live-demo.md).  
**Main evidence:** [Method, formulas and reference case](docs/method.md)  
**Spanish version:** [README.es.md](README.es.md)

## Problem and constraints

Decide whether the deposit justified an investment. Lack of drilling limited certainty about vein continuity, rock-mass quality varied, and the economics assumed existing equipment. See [Problem statement](docs/03-problem-statement.md).

## Approach and decision

Selective underground mining following the vein, chosen for selectivity and lower waste movement. See [Methodology](docs/05-methodology.md) and [System architecture](docs/06-system-architecture.md).

## Result and validation

The study reported favourable economic indicators under its 2018 assumptions (original figures not published). Execution and operating impact are not documented. The method note re-derives the unit costs and records eight source discrepancies, two unresolved. The DEG-03 engine and its tests reproduce the reference unit costs within the documented tolerance; the demo is not started. See [Validation and testing](docs/09-validation-and-testing.md) and [Business impact](docs/10-business-impact.md).

## Documentation

English (the Spanish equivalents are in [docs/es/](docs/es/01-resumen-ejecutivo.md)):

1. [Executive summary](docs/01-executive-summary.md)
2. [Business context](docs/02-business-context.md)
3. [Problem statement](docs/03-problem-statement.md)
4. [Requirements](docs/04-requirements.md)
5. [Methodology](docs/05-methodology.md)
6. [System architecture](docs/06-system-architecture.md)
7. [Data architecture](docs/07-data-architecture.md)
8. [Implementation](docs/08-implementation.md)
9. [Validation and testing](docs/09-validation-and-testing.md)
10. [Business impact](docs/10-business-impact.md)
11. [Live demo](docs/11-live-demo.md)
12. [Lessons learned](docs/12-lessons-learned.md)

Supporting notes (Spanish): [method](docs/method.md), [technical note](docs/technical-analysis.md), [field evidence](docs/field-evidence.md), [workflow](docs/workflow.md), [executive summary deliverable](deliverables/executive-summary.md) and the [synthetic cash-flow example](data/cash-flow-example.md). The older `docs/NN_*.md` files predate the template and are pending migration.

## Code and data

```mermaid
flowchart LR
    A[Synthetic inputs<br/>geometry, equipment, unit prices] --> B[Validation<br/>types, ranges, units]
    B --> C[Unit costs, CLP/t<br/>drilling, blasting, loading, haulage]
    C --> D[Total cost per tonne<br/>checked against the reference case]
    C --> E[Sensitivity<br/>one variable at a time]
    F[Cash flows] --> G[NPV]
```

`src/deg_feasibility/model.py` implements the unit-cost and NPV formulas from [docs/method.md](docs/method.md) with `Decimal` arithmetic, input validation (types, finiteness, ranges, units) and a one-variable sensitivity helper. Reference inputs are synthetic; no private data is used. The reference unit costs are checked against the tolerances in section 4 of the method (total about 8,488 CLP/t). Tests are in [tests/](tests/).

```bash
cd 01-engineering-degree-project
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest tests -v
PYTHONPATH=src python -c "from deg_feasibility import *; print(unit_costs()['total'])"
```

API:

- `unit_costs(params=None) -> dict`: drilling, blasting, loading, haulage and total (`Decimal`, CLP/t). Without an argument it uses `REFERENCE_PARAMS`.
- `npv(cashflows, rate) -> Decimal`: `CF0` at t = 0; `rate` as a fraction (0.10 = 10 %).
- `sensitivity(params, var, values) -> list`: recomputes the total for each value of one parameter; returns `value`, `total` and `delta_vs_base`.

Invalid inputs (missing, unknown, non-numeric, non-finite, booleans or out of range) raise `ValidationError`.

Limits: the engine does not reproduce the original cash flow (tables pending, see method sections 3 and 5) and does not replace an economic evaluation; source discrepancies D1–D8 are kept as recorded.

## Evidence labels

- **Historical (declared):** what happened, as stated by the author. No original artefact is published.
- **Inspected artefact:** an original was reviewed; only an anonymised summary is published.
- **Reconstruction:** a new rebuild from the private source, without its figures.
- **Simulation:** synthetic data modelling the situation; no claim about the real system.
- **Prototype:** a new proposal not used in operation (the DEG-03 engine).

## Confidentiality

This case comes from a real mining study. To respect the confidentiality of the company and the site, their names and the original files are not published. The calculation engine reproduces the unit costs reported in that study (8,487.73 CLP/t) within the method's tolerances; the remaining figures are illustrative values that follow the same method.
