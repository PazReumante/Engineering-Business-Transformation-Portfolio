# 09 Validation and testing

**Evidence label:** original work and today's improvement (cross-check of the thesis figures, D1 to D8).

## How the result was validated

- At the time: academic evaluation of the thesis. Its content is not published.
- In this portfolio: the unit-cost calculations were re-derived by hand in [method](method.md), which gives a published total and a recalculated total differing by a rounding amount. This is a documentary check, not an automated test.

## Requirement coverage

| Requirement ID | Check | Result | Evidence |
|---|---|---|---|
| R-01 to R-08 | Documentary review against the thesis text | partial: R-06 has pending items (image-only tables) | [method](method.md) |
| R-09 | Automated tests: reference case within the method's tolerances, unit consistency, NPV | pass | [test_model.py](../tests/test_model.py) |
| R-10 | Review: the engine holds only the study's reference values; no site name or original file | pass (review) | [model.py](../src/deg_feasibility/model.py) |
| R-11 | Automated test: sensitivity is monotonic and validates its inputs | pass | [test_model.py](../tests/test_model.py) |

## Known limitations

- Eight source discrepancies recorded; two unresolved.
- No sensitivity analysis in the source.
- Regulatory approval and closure execution are not documented.
- These checks are the author's own; an independent review is pending.

Previous: [Implementation](08-implementation.md). Next: [Business impact](10-business-impact.md).

Español: [09-validacion-y-pruebas.md](es/09-validacion-y-pruebas.md)
