# 2026 version: my operational and financial control files

The six files I made in 2026, kept as I built them: same sheets, formulas, tables, validation lists, pivot tables, slicers, timelines and charts. Four things changed for this portfolio: company, client, provider and person names are gone, the case data is replaced with real public data (Spanish sale listings and public-sector contracts), the rebate is out of the billing workbook, and the colours follow my palette, without images. Spanish version: [README.es.md](README.es.md).

## Files

| File | What it is |
|---|---|
| [`Control_Operativo_Tasaciones_2026.xlsx`](Control_Operativo_Tasaciones_2026.xlsx) | Operational control: one row per case, from the first request to closure, with a dashboard. |
| [`Control_Facturacion_Tasaciones_2026.xlsx`](Control_Facturacion_Tasaciones_2026.xlsx) | Financial control: provider invoices, own invoices and consolidations. |
| [`presentations/Control_Operativo_Tasaciones_2026.pptx`](presentations/Control_Operativo_Tasaciones_2026.pptx) | The operational control explained in 12 slides: purpose, flow, states, rules and daily use. |
| [`presentations/Control_Facturacion_Tasaciones_2026.pptx`](presentations/Control_Facturacion_Tasaciones_2026.pptx) | The financial control in 11 slides: provider invoice, approval, reconciliation and close. |
| [`manual/Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf`](manual/Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf) | The model and usage procedure, two pages: what each control does, what it stops and how it fits the company systems. |
| [`report/Informe_Dashboard_Control_Facturacion_Tasaciones.docx`](report/Informe_Dashboard_Control_Facturacion_Tasaciones.docx) | My diagnosis of the shared sheet the team used before. |

GitHub previews the PDF; the other files open after download in Excel, PowerPoint or Word. The presentations have empty spaces where the original images were.

## Operational control

| Sheet | What it does |
|---|---|
| Control Operativo Tasaciones | 56 cases. Counters at the top (total, urgent, blocked, follow-up) and the daily rule: urgent and blocked first, then follow-up by age. |
| ARRAS VENTA 01-07 | Cases with a signed sale deposit, days on the balance since signing, and duplicate entries marked. |
| Hoja2 | The lists behind the drop-downs: states, providers and deposit status. |
| Dashboard | Filters by month, provider and state, with two charts. |

The columns that carry the method:

| Column | Rule |
|---|---|
| Days since request / since order | `TODAY()` minus the date, only when the cell holds a date; empty while the step has not happened. |
| Alert | **Blocked** if the state is an issue or works in progress; **OK** if the report is received or the case is complete; **Urgent** at 10 days or more since the request; otherwise **Follow-up**. |
| Suggested action | Urgent: contact the provider and prioritise. Blocked: review the issue and escalate. Follow-up: follow up. OK: close or file. |
| Priority | 1 for urgent or blocked, 2 for follow-up, 4 for OK. |

## Financial control

| Sheet | What it does |
|---|---|
| TASACIONES_BUY | One row per provider invoice: net amount, VAT, total, business line, own invoice, status and whether the case is registered in the company systems. |
| COD_SOCIEDAD | Case code against location, for lookups. |
| CON_TAS | Pivot table of invoices by month and provider, with slicers and a timeline. |
| PARTICULAR_SELL | Invoices to private clients, with collected, issued and pending totals. |
| Lista validación datos | The lists behind the drop-downs: providers, invoice states and registration states. |

## Usage procedure

1. Update the operational control first: new cases, state changes, dates and issues of the day.
2. Advance a case only when its critical data is complete.
3. Work from priority 1 down; every blocked case gets an owner and a next step.
4. Register every invoice received against its case: every case taken on must have one.
5. Check amounts, VAT and allocation.
6. Pass data to the company systems only once it is verified, and close a case financially only when its invoice is approved.

## Data in the files

- Case codes, locations and reference prices come from real 2018 sale listings in Madrid, Barcelona and Valencia, from the idealista18 dataset (ODbL 1.0). Source and fields: [data/idealista18](../data/idealista18/README.md).
- The dates and states of the operational control, and the invoice amounts and dates, come from real contracts on Spain's Public Sector Procurement Platform: 56 contracts from December 2026 in the control, 61 from November 2026 in ARRAS and 54 awarded lots from 2019 and 2020, between €100 and €700 excluding VAT, in the invoices. Source, rules and the contract behind each row: [data/placsp](../data/placsp/README.md).
- The rebate is out of the billing workbook, with its calculator, its pivot table and its six columns, because its brackets were company figures and no public dataset carries an equivalent value.
- Providers, group companies and private clients appear as TASADORA A to L, SOCIEDAD 1 and 2 and CLIENTE PARTICULAR 1 to 3. Identity numbers read "anonimizado" and invoice numbers are neutral sequences.
- No register cell is empty, and no date or amount was invented to fill one. Each case's own state says why a value is missing: **Pendiente** (the step has not happened yet, or the contract is not awarded yet), **Sin asignar** (no provider assigned yet), **Pendiente de emisión** (own invoice not issued yet) and **No aplica** (duplicate entry or cash purchase).
- So that these labels do not break any count, the day counts and the Dashboard's orders count read only cells that hold a date. With my original data, that change altered no result; the only new formulas are 14 days-on-the-balance counts that were missing.

## Limits

- The day counts use `TODAY()`, so they grow every time the workbook is opened; the alerts change with them.
- The Dashboard's filters by month or state now count cases with no provider assigned; before, those cases were left out of the filtered views.
- The manual still describes the rebate as part of the original procedure, without figures; the published workbook no longer carries it.
- Alert colours (red, amber, green and colour scales) are kept as I set them, because they carry meaning.
