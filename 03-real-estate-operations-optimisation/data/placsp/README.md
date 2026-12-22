# Data: Spanish Public Sector Procurement Platform

The dates, states and amounts in the two 2026 workbooks come from real Spanish public contracts. No value comes from the company, and none was invented. Spanish version: [README.es.md](README.es.md).

| File | What it is |
|---|---|
| `convert_placsp.py` | Converts feed pages (CODICE, `.atom`) into a flat CSV, one row per awarded lot. |
| `operations_contracts.csv` | The 117 contracts used in the operations workbook, with the sheet and row of each. |
| `billing_lots.csv` | The 54 lots used in the billing workbook, with the sheet and row of each. |

## Source

Ministerio de Hacienda. *Licitaciones publicadas en los perfiles del contratante ubicados en la Plataforma de Contratación del Sector Público, excluyendo los contratos menores* (tenders published on the contracting-authority profiles of the platform, minor contracts excluded). Entry in Spain's national open-data catalogue: <https://datos.gob.es/es/catalogo/e05250001-licitaciones-publicadas-en-los-perfiles-del-contratante-ubicados-en-la-plataforma-de-contratacion-del-sector-publico-excluyendo-los-contratos-menores>. The terms of use are the Ministry's legal notice, linked from that entry.

Pages of the `licitacionesPerfilesContratanteCompleto3` feed that were used:

- Operations workbook: the feed's main page, updated on 14-12-2026 at 20:18 (Madrid time).
- Billing workbook: `…_20200701_202323_4`, `_5`, `_8` and `_9`, and `…_20201021_202312`, `_1` and `_2`.

The pages are not in the repository because of their size. They carry names, e-mails and phone numbers of contracting bodies and awarded companies; the converter writes none of those fields.

## How they were used

### Operations workbook (`Control_Operativo_Tasaciones_2026.xlsx`)

One record per contract, ordered by publication date. When a contract has lots, the earliest award date among them is taken.

| Sheet | Column | Contract field |
|---|---|---|
| Control Operativo Tasaciones | Fecha consulta | First publication (December 2026) |
| | Fecha ALTA encargo | Award; «Pendiente» when the contract is not awarded yet |
| | Estado and Estado arras | File status (next table) |
| ARRAS VENTA 01-07 | Fecha firma | First publication (November 2026) |
| | Fecha consulta mail | End of the bidding period; «pendiente» when the feed does not carry it |
| | Fecha alta | Award; «pendiente» when the contract is not awarded yet |
| | Reporte alta / Comentarios | File status in words |
| | Documento de referencia | File number |

| Status in the feed | State in the workbook | Estado arras |
|---|---|---|
| PRE (prior notice) | Pendiente consulta | Pendiente |
| PUB (published) | Consulta enviada | Pendiente |
| EV (under evaluation) | Informe en curso | Pendiente |
| ADJ (awarded) | Informe recibido | Firmadas |
| RES (resolved) | Completado | Firmadas |

Case codes, addresses and reference prices still come from [idealista18](../idealista18/README.md). The formulas, the dashboard and the alert rules are the workbook's own.

### Billing workbook (`Control_Facturacion_Tasaciones_2026.xlsx`)

Awarded lots with an amount excluding VAT between €100 and €700, a range that covers the fees in the original workbook, were ordered by award date. The first 51 go to TASACIONES_BUY and the next 3 to PARTICULAR_SELL.

| Workbook column | Lot field |
|---|---|
| Valor neto (both sheets) | Awarded amount excluding VAT |
| fecha factura tasadora (TASACIONES_BUY) and fecha (PARTICULAR_SELL) | Award date |
| fecha emisión TS (TASACIONES_BUY) | Date of the lot's latest record: the most recent of award, formalisation and update |

The lots in that range are in the 2019 and 2020 pages, so the invoices carry dates from those years.

VAT and total come from the workbook's own formulas (21 %). Codes, addresses, invoice numbers, entities, states and registration marks are the workbook's own. The rebate was taken out of the workbook: its calculator, its pivot table and its six columns. No public dataset carries an equivalent figure.

With this, TASACIONES_BUY adds up to €20,452.67 net and €24,747.73 with VAT across 51 invoices, and PARTICULAR_SELL to €1,281.14 net.

## CSV columns

In `operations_contracts.csv`, `lots` counts the contract's lots and `awarded` is the earliest award. In `billing_lots.csv`, `lot` is `single` when the contract has no lots. In both, `none in feed` marks a field the feed does not carry: there are no empty cells.

## Rebuilding the feed CSV

```bash
python -I convert_placsp.py placsp-2020.csv licitacionesPerfilesContratanteCompleto3_2020*.atom
```

When the same contract appears in several pages, the version with the latest `updated` date is kept. The `missing` column of the output lists the fields the feed does not carry; the converter fills none of them in.

The script that wrote the values into the workbooks is not here, because it reads my original files, which stay private.
