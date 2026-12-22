# Real Estate Operations Optimisation

How to take daily control of a process where each case moves through several steps and ends in money owed, paid or claimed. The method comes from a control I designed in 2026 for orders placed with external providers and billed per order: I diagnosed the shared workbook the team used, split it into an operational control and a financial control joined by one key, and wrote the procedure for using them. This folder holds my 2026 files without company names and adds what I would build today, run on a public event log: automatic checks across operations, finance and payments.

**Project ID:** RE  
**Individual contribution:** diagnosis, design of both controls and the usage procedure (2026); removing the names, the replacement data and today's checks were made for this portfolio.  
**Project status:** in progress  
**Demo:** not started. No demo is live.  
**Spanish version:** [README.es.md](README.es.md)

## What I found, what I did, how I would improve it

| Stage | Content |
|---|---|
| What I found | One shared sheet held operations, billing and follow-up together. It carried `#REF!` references and columns its query could not read. Its used range reached the sheet limit (1,048,576 rows × 16,384 columns) while real data filled about 0.5 % of it. Duplicates, blanks and wrong amounts were only caught by eye, and delays were not visible to the team or to the systems downstream. |
| What I did | Two controls, each with one purpose. The operational control keeps the real state of every case until closure and makes sure critical data is complete before a step moves on. The financial control makes sure every case has a controlled invoice, a correct allocation and a traceable close. A bridge key joins them. Usage rules: update the control first and pass only verified data to the systems; every case taken on must have an invoice. |
| How I would improve it | The 2026 control reads one row at a time. Today I would add checks that compare the records of a case with each other: steps against money, payments against the total the system recorded, closures against what is still owed. Each difference becomes a finding with an owner, and nothing is changed automatically. |

## The two versions

| Folder | What it holds |
|---|---|
| [`version-2026-excel-control/`](version-2026-excel-control/README.md) | My 2026 files as I made them, without company names, in my palette and without images: the operational and financial workbooks, their two presentations, the usage manual and the diagnosis report. Case data comes from real public sources: sale listings (idealista18) and Spanish public contracts (PLACSP). |
| [`version-today-control-checks/`](version-today-control-checks/README.md) | Ten automatic checks over the whole log, with the findings file and a summary per check. |
| [`version-today-process-analyzer/`](version-today-process-analyzer/README.md) | A web page that applies the same method to the event log of any process: data quality, a priority queue with an alert rule set per stage, time between stages, process paths and reconciliation of two tables. |

## Today's version on public data

The data is the Road Traffic Fine Management Process log: 150,370 fines and 561,470 events, from 2000 to 2013. Each fine is created, mailed and notified; if it is not paid within 60 days of notification it gets a penalty, and it may be paid, appealed or sent to credit collection. It has the shape of the original process: a case, a sequence of steps, an amount owed and the payments made. The 2026 alert rule is adapted in code to this log (blocked, OK, urgent within 10 days of a step's deadline, otherwise follow-up), so both approaches can be compared on one set of data. Source and terms: [data/road-traffic-fines/README.md](data/road-traffic-fines/README.md).

- **2026 alert rule**, on the 5,906 fines created between July and December 2011, at a cut date of 31 March 2012: 3,624 urgent (61.4 %), 1,804 closed, 289 in follow-up and 189 blocked. Of the 3,624 urgent cases, 2,523 were already past their payment deadline, so the alert does not separate what is overdue from what is about to expire.
- **Today's checks**, on the whole log: 10,846 findings in 10,795 cases, 10,680 for finance and 166 for operations. At the end of the log, 1,188 of them fall on cases that the 2026 alert marks as closed, and 1,152 of those are overpayments: the per-row control shows the case as done and cannot see the money left to return.

## How to run it

From this folder, with Python 3.12 and the pinned packages:

```bash
python -m pip install -r requirements.txt
python -m pytest -q tests
PYTHONPATH=src python -m opcontrol.build --today out
```

`opcontrol.build` writes the findings of today's version to `out/`. The tests check the rules and the findings, and check that the six 2026 files keep their sheets, formulas, tables, pivot tables, slicers and timelines, carry no company name and use only palette colours in the presentations.

## Code

| Module | Role |
|---|---|
| `opcontrol.log` | Reads the event file and builds one record per case, in cents. |
| `opcontrol.rules_2026` | The 2026 alert rule adapted to the public log, row by row: state at a cut date, alert, action, priority and financial status. |
| `opcontrol.checks` | Today's ten checks. |
| `opcontrol.build` | Regenerates the findings of today's version. |

The twelve standard documentation sections (see [conventions](../docs/conventions.md)) are not written yet.

## Confidentiality

The 2026 files are mine, published without any company, client, provider or person name, identity number, invoice number, address or file path. Case codes, locations and reference prices come from real listings in idealista18 ([data/idealista18](data/idealista18/README.md), ODbL 1.0). Dates, states and invoice amounts come from real public contracts on Spain's Public Sector Procurement Platform ([data/placsp](data/placsp/README.md)). The rebate is out of the billing workbook, because its brackets were company figures. The originals stay private. Every figure in today's version comes from the public log.
