# 07 Data architecture

**Evidence label:** inspected artefact (private source data) and simulation (public example).

- **Original data:** technical information and field observations, private. None is published ([data note](../data/metadata.md)).
- **Tables that exist only as images** in the source (cost summary, tariffs, cash flow) could not be extracted as text. What depends only on them is marked pending in [method](method.md).
- **Public data:** one synthetic cash-flow example in currency-neutral units ([example](../data/cash-flow-example.md)). It illustrates the discount logic and is not the real case.
- **For DEG-03:** the engine's reference inputs are the values documented in the [method](method.md) note, with the unit and plausibility range of each one declared in [model.py](../src/deg_feasibility/model.py). No private file is used.

Previous: [System architecture](06-system-architecture.md). Next: [Implementation](08-implementation.md).

Español: [07-arquitectura-de-datos.md](es/07-arquitectura-de-datos.md)
