# 09 Validation and testing

**Evidence label:** historical (declared) and reconstruction (documentary cross-check).

## How the result was validated

- At the time: academic evaluation of the thesis (declared). Its content is not published.
- In this portfolio: the unit-cost calculations were re-derived by hand in [method](method.md), which gives a published total and a recalculated total differing by a rounding amount. This is a documentary check, not an automated test.

## Requirement coverage

| Requirement ID | Check | Result | Evidence |
|---|---|---|---|
| R-01 to R-08 | Documentary review against the thesis text | partial: R-06 has pending items (image-only tables) | [method](method.md) |
| R-09 | DEG-03 engine tests | not verified (not started) | none |
| R-10 | Synthetic-only inputs | not verified (no engine yet) | none |
| R-11 | Sensitivity analysis | not verified (no engine yet) | none |

## Known limitations

- Eight source discrepancies recorded; two unresolved.
- No sensitivity analysis in the source.
- Regulatory approval and closure execution are not documented.
- No QA verdict yet for this case. This self-check is not a QA approval.

Previous: [Implementation](08-implementation.md). Next: [Business impact](10-business-impact.md).

Español: [09-validacion-y-pruebas.md](es/09-validacion-y-pruebas.md)
