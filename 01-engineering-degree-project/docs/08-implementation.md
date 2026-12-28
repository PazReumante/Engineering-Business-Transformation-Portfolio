# 08 Implementation

**Evidence label:** original work for the study; today's improvement for DEG-03.

## Steps

1. The 2018 study followed its eight milestones (see [methodology](05-methodology.md)).
2. The portfolio case documents that study: method note ([method](method.md)), [technical note](technical-analysis.md), [field evidence](field-evidence.md) and the first-year cash flow.
3. **DEG-03 engine (prototype).** [`model.py`](../src/deg_feasibility/model.py) implements the unit-cost and NPV formulas of the method with `Decimal` arithmetic, input validation and a one-variable sensitivity helper. Its 23 tests are in [tests/](../tests/test_model.py). It does not reproduce the original cash flow.

## Tools

The original study's tools are not declared in the material available to this case. This documentation uses Markdown; the DEG-03 engine uses Python and the standard library, with `pytest` for the tests.

## How to reproduce

The original artefacts are private, so the study itself cannot be rerun. Two items can: the first-year cash flow with the thesis figures, through the spreadsheet formula in the [cash flow](../data/cash-flow-example.md), and the DEG-03 engine, with the commands in the [case summary](../README.md#code-and-data).

Previous: [Data architecture](07-data-architecture.md). Next: [Validation and testing](09-validation-and-testing.md).

Español: [08-implementacion.md](es/08-implementacion.md)
