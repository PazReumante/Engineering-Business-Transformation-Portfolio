# BPA-02 — ETL, data migration and KPI calculation

> **Nature of the data: simulation, 100 % synthetic.** The seven contracts, plants,
> files and figures are invented from scratch. They do not come from any employer,
> client or plant, and must not be read as anyone's historical results.
> See `docs/PRIVACY.md`. Spanish version: [etl-migracion.es.md](etl-migracion.es.md).

- **Task:** FRO-32 (phase 03) · depends on BPA-01 ([KPI dictionary](kpi-dictionary.md) v0.3)
- **Evidence status:** simulation + prototype code with automated tests. Not run on real data.

## What it does

| Module (`src/bpa/`) | Role |
| --- | --- |
| `etl.py` | Reads CSV/XLSX sources and standardises them. One `SourceSpec` per source describes headers, delimiter, date encoding (ISO, `dd/mm/yyyy`, epoch, Excel serial), pause unit (hours/minutes), decimal separator and status vocabulary. |
| `migration.py` | Versioned source→destination mapping (`MAPPING_VERSION = "map-v1"`), SQLite destination, explicit deduplication, rejects, reconciliation, idempotent load. |
| `kpis.py` | KPI-01, KPI-03, KPI-07, KPI-08 exactly as in the dictionary; portfolio ratios are Σ numerators / Σ denominators. |
| `synthetic.py` | Generates the 14 synthetic source files (7 ticket + 7 invoice sources, 7 different schemas, 4 CSV variants and 3 XLSX). |
| `xlsx.py` | Standard-library XLSX reader/writer. XLSX files are never committed (repo policy); tests generate them at run time. |

## Rules

- **Money:** integer cents. An amount with more than two decimals is **rejected**
  (`AMOUNT_PRECISION`), never rounded.
- **Time:** local naive timestamps in the fixed UTC−03:00 of dictionary §3.1.
- **Keys:** `(contract_id, ticket_id)` and `(contract_id, invoice_id)`.
- **Deduplication:** identical rows with the same key → first kept, the rest counted as
  `duplicates`. Same key with different content → **all copies rejected** (`KEY_CONFLICT`).
- **Rejects** (stored in table `rejects` with reason and row number): missing key/date/amount,
  unparseable date or number, unknown status, closed before opened, net time ≤ 0,
  negative pause or amount, invoice issued before period close.
- **Snapshot semantics:** each source is the full state of its (contract, entity). Rows no
  longer present are removed and counted as `removed`; stale rejects are replaced.
- **Reconciliation per source:** `read = loaded + duplicates + rejected` (rows and cents);
  destination row count and cent total equal the loaded ones (`SourceReport.reconciled`).
  Rejected rows whose amount is unparseable are counted in `unparsed_amount_rows`.
- **Idempotence:** re-running on unchanged sources gives `inserted = updated = removed = 0`
  and an identical destination.
- **KPI status:** `N/A` when the denominator is 0; `CONFIG_FALTANTE` for a contract without
  configuration (excluded from the portfolio); KPI-07 is `PROVISIONAL` while the 60-day window
  is open.

## How to verify

```sh
cd 04-business-process-automation
python3 -m unittest discover -s tests -v          # 21 tests
PYTHONPATH=src python3 -m bpa.synthetic /tmp/bpa   # export the synthetic sources (mkdir first)
```

## Limitations

- Only KPI-01, 03, 07 and 08 are implemented; KPI-02, 04, 05, 06, 09, 10 and KPI-C are not.
- The `PARCIAL` rule (dictionary §7.4), blocked invoices (KPI-08) and outlier flagging are not
  implemented. Contract SLA values are the dictionary's synthetic parameters.
- Not yet reviewed by QA (QG-01…QG-06).
