# 06 System architecture

**Evidence label:** original work (the study's logic) and today's improvement (the DEG-03 engine).

There was no software system in the original study. The "architecture" is the chain of technical decisions:

1. Characterise the deposit (survey and geotechnical observations).
2. Select the extraction approach (geometry, selectivity, rock mass).
3. Plan operations (production scope, equipment assumptions).
4. Compute unit costs per operation: drilling, blasting, loading and hauling, transport.
5. Evaluate cash flow (revenue by grade tier, variable and fixed costs, tax, discount rate).
6. Add environmental assessment and closure.

**DEG-03 engine (prototype):** a calculation module that implements the unit costs of step 4 and the NPV formula, following the formulas and tolerance table in [method](method.md) ([model.py](../src/deg_feasibility/model.py)). The full cash flow of step 5 is not implemented, because its source tables exist only as images.

Previous: [Methodology](05-methodology.md). Next: [Data architecture](07-data-architecture.md).

Español: [06-arquitectura-del-sistema.md](es/06-arquitectura-del-sistema.md)
