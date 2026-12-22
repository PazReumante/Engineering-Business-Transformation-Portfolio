# ADR-004: Original files of the operational and financial control case

Status: Accepted (2026-12-21). Paz approved committing her files ("sube la PR").
Project: 03-real-estate-operations-optimisation

## Context

The 2026 version of this case is the work Paz made in 2026: two Excel workbooks, two presentations, a usage manual and a diagnosis report. A first draft of this case rebuilt the workbooks with code on a public event log. Paz rejected it: the evidence is her own files, kept as she made them, without the company's brand. The repository blocks Office and PDF files ([ADR-003](ADR-003-scada-workbooks.md)), so each file needs an exact-path exception.

## Decision

Six exact paths under `03-real-estate-operations-optimisation/version-2026-excel-control/` are exempt in `.github/forbidden-files-exceptions.txt`:

| File | What it is |
|---|---|
| `Control_Operativo_Tasaciones_2026.xlsx` | Operational control: one row per case, state, days, alert, suggested action, priority and a dashboard with filters |
| `Control_Facturacion_Tasaciones_2026.xlsx` | Financial control: provider invoices, own invoices, pivot consolidation with slicers and a timeline |
| `presentations/Control_Operativo_Tasaciones_2026.pptx` | Presentation of the operational control |
| `presentations/Control_Facturacion_Tasaciones_2026.pptx` | Presentation of the financial control |
| `manual/Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf` | Model and usage procedure |
| `report/Informe_Dashboard_Control_Facturacion_Tasaciones.docx` | Diagnosis of the shared sheet the team used before |

The files are edited at the XML level only, so formulas, tables, validations, pivots, slicers, timelines and charts stay as Paz built them. The changes are:

- Company, group, client, provider and person names replaced by neutral labels (TASADORA A, SOCIEDAD 1, CLIENTE PARTICULAR 1); identity numbers and invoice numbers replaced; company metadata and file paths removed.
- Case codes, locations and reference prices replaced with real listings from the idealista18 dataset ([data/idealista18](../../03-real-estate-operations-optimisation/data/idealista18/README.md), ODbL 1.0). Dates, states and invoice amounts replaced with real Spanish public contracts ([data/placsp](../../03-real-estate-operations-optimisation/data/placsp/README.md)). The rebate calculator, its pivot table and its six columns were removed, because the brackets were company figures with no public equivalent.
- Colours mapped to Paz's palette; alert colours (red, amber, green and colour scales) kept, because they carry meaning. Images removed from the presentations.

## Conditions

- The match is on the exact path; any other Office or PDF file still fails. A new exception needs Paz's approval and an update to this ADR and to `tests/ci/test_scanners.py`.
- `03-real-estate-operations-optimisation/tests/test_version_2026_files.py` checks every part of the six files for brand terms, checks that the workbooks keep their sheets, formulas, tables, pivots, slicers and timelines (the rebate parts excepted), that every public value matches its row in `data/placsp`, that the presentations have no images and use only palette colours, and that the manual carries no brand metadata.
- The originals and the replacement script stay private, because the script reads the originals.

## Alternatives

| Alternative | Decision |
|---|---|
| Workbooks rebuilt by code on a public log | Rejected by Paz: they are not her work |
| PNG captures only | Rejected: the formulas and the structure are the evidence |
| Her files, without names, with real replacement data | Adopted |
