"""Versioned source->destination migration with explicit dedup, rejects and
reconciliation. Destination: SQLite. Re-running on the same sources is a no-op.

Rules (documented in docs/etl-migration.md):
* Key: (contract_id, ticket_id) / (contract_id, invoice_id).
* Exact duplicate rows (same key, same content): first kept, the rest are
  counted as ``duplicates`` (never silently dropped).
* Same key with different content: ALL copies are rejected as KEY_CONFLICT.
* A source is a full snapshot of its (contract, entity): destination rows
  absent from the snapshot are removed and counted as ``removed``.
* Reconciliation: read == loaded + duplicates + rejected, rows and cents; and
  destination counts/totals equal the loaded ones.
"""
import sqlite3
from dataclasses import dataclass, field

from .etl import Reject, SourceSpec, extract, standardise

MAPPING_VERSION = "map-v1"
CONTRACTS = ("C-01", "C-02", "C-03", "C-04", "C-05", "C-06", "C-07")

def _sm(closed, cancelled, duplicate):
    return {closed: "closed", cancelled: "cancelled", duplicate: "duplicate"}


TICKET_SPECS = (
    SourceSpec("C-01", "ticket", "csv", "tickets_C-01.csv",
               {"ticket_id": "ticket_id", "opened_at": "opened", "closed_at": "closed",
                "paused": "paused_h", "status": "state", "priority": "prio"},
               "iso", pause_unit="hours", status_map=_sm("closed", "cancelled", "dup"),
               priority_map={"normal": "normal", "query": "consulta"}),
    SourceSpec("C-02", "ticket", "csv", "tickets_C-02.csv",
               {"ticket_id": "Ticket", "opened_at": "Apertura", "closed_at": "Cierre",
                "paused": "Pausa_min", "status": "Estado", "priority": "Prioridad"},
               "dmy_hm", delimiter=";", status_map=_sm("cerrado", "cancelado", "duplicado"),
               priority_map={"normal": "normal", "consulta": "consulta"}),
    SourceSpec("C-03", "ticket", "csv", "tickets_C-03.csv",
               {"ticket_id": "id", "opened_at": "open_ts", "closed_at": "close_ts",
                "paused": "paused_minutes", "status": "status"},
               "epoch", status_map=_sm("closed", "cancelled", "duplicate")),
    SourceSpec("C-04", "ticket", "csv", "tickets_C-04.csv",
               {"ticket_id": "TKT", "opened_at": "T_ABIERTO", "closed_at": "T_CIERRE",
                "paused": "PAUSA_H", "status": "EST"},
               "iso", delimiter="|", decimal=",", pause_unit="hours",
               status_map=_sm("c", "x", "d")),
    SourceSpec("C-05", "ticket", "xlsx", "tickets_C-05.xlsx",
               {"ticket_id": "Folio", "opened_at": "Abierto", "closed_at": "Cerrado",
                "paused": "Pausa (min)", "status": "Situacion"},
               "excel_serial", sheet="Tickets",
               status_map=_sm("cerrado", "anulado", "repetido")),
    SourceSpec("C-06", "ticket", "xlsx", "tickets_C-06.xlsx",
               {"ticket_id": "ref", "opened_at": "start", "closed_at": "end",
                "paused": "hold_hours", "status": "state"},
               "iso", sheet="Log", pause_unit="hours",
               status_map=_sm("done", "void", "dupe")),
    SourceSpec("C-07", "ticket", "xlsx", "tickets_C-07.xlsx",
               {"ticket_id": "No", "opened_at": "Alta", "closed_at": "Baja",
                "paused": "Pausa", "status": "Estado", "priority": "Tipo"},
               "dmy_dash", sheet="T", status_map=_sm("ok", "cancel", "dup"),
               priority_map={"std": "normal", "info": "consulta"}),
)


def _inv(cid, fmt, filename, cols, date_format, delimiter=",", decimal=".", sheet="Sheet1",
         true=("1", "true", "yes", "y", "s", "si"), false=("0", "false", "no", "n")):
    return SourceSpec(cid, "invoice", fmt, filename, cols, date_format, delimiter=delimiter,
                      sheet=sheet, decimal=decimal, true_values=true, false_values=false)


_IC = {"invoice_id": "inv_id", "period_close": "period_end", "issued_on": "issued",
       "amount": "total", "corrected": "amended"}
_IC_ES = {"invoice_id": "Factura", "period_close": "CierrePeriodo", "issued_on": "Emision",
          "amount": "Importe", "corrected": "Corregida"}

INVOICE_SPECS = (
    _inv("C-01", "csv", "invoices_C-01.csv", _IC, "iso_date"),
    _inv("C-02", "csv", "invoices_C-02.csv", _IC_ES, "dmy_date", ";", ","),
    _inv("C-03", "xlsx", "invoices_C-03.xlsx", _IC_ES, "iso_date", sheet="Facturas"),
    _inv("C-04", "csv", "invoices_C-04.csv", _IC, "dmy_date"),
    _inv("C-05", "csv", "invoices_C-05.csv", _IC_ES, "iso_date", ";", ","),
    _inv("C-06", "xlsx", "invoices_C-06.xlsx", _IC, "dmy_date", sheet="Invoices"),
    _inv("C-07", "xlsx", "invoices_C-07.xlsx", _IC_ES, "iso_date", decimal=",", sheet="Fact"),
)

ALL_SPECS = TICKET_SPECS + INVOICE_SPECS

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
  contract_id TEXT NOT NULL, ticket_id TEXT NOT NULL,
  opened_at TEXT NOT NULL, closed_at TEXT NOT NULL, paused_min INTEGER NOT NULL,
  status TEXT NOT NULL, priority TEXT NOT NULL, mapping_version TEXT NOT NULL,
  PRIMARY KEY (contract_id, ticket_id));
CREATE TABLE IF NOT EXISTS invoices (
  contract_id TEXT NOT NULL, invoice_id TEXT NOT NULL,
  period_close TEXT NOT NULL, issued_on TEXT NOT NULL, amount_cents INTEGER NOT NULL,
  corrected INTEGER NOT NULL, mapping_version TEXT NOT NULL,
  PRIMARY KEY (contract_id, invoice_id));
CREATE TABLE IF NOT EXISTS rejects (
  contract_id TEXT NOT NULL, entity TEXT NOT NULL, row_no INTEGER NOT NULL,
  reason TEXT NOT NULL, amount_cents INTEGER, mapping_version TEXT NOT NULL,
  PRIMARY KEY (contract_id, entity, row_no));
"""


def connect(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn


def _row(rec):
    if rec.__class__.__name__ == "Ticket":
        return (rec.contract_id, rec.ticket_id, rec.opened_at.isoformat(),
                rec.closed_at.isoformat(), rec.paused_min, rec.status, rec.priority,
                MAPPING_VERSION)
    return (rec.contract_id, rec.invoice_id, rec.period_close.isoformat(),
            rec.issued_on.isoformat(), rec.amount_cents, int(rec.corrected), MAPPING_VERSION)


@dataclass
class SourceReport:
    contract_id: str
    entity: str
    read: int = 0
    loaded: int = 0
    duplicates: int = 0
    rejected: int = 0
    inserted: int = 0
    updated: int = 0
    unchanged: int = 0
    removed: int = 0
    # money (invoices only), integer cents; rows without a parseable amount are
    # counted in ``unparsed_amount_rows`` and excluded from the cent totals.
    cents_read: int = 0
    cents_loaded: int = 0
    cents_duplicates: int = 0
    cents_rejected: int = 0
    unparsed_amount_rows: int = 0
    dest_rows: int = 0
    dest_cents: int = 0
    reject_reasons: dict = field(default_factory=dict)

    @property
    def reconciled(self):
        rows_ok = self.read == self.loaded + self.duplicates + self.rejected
        dest_ok = self.dest_rows == self.loaded
        if self.entity == "invoice":
            cents_ok = (self.cents_read == self.cents_loaded + self.cents_duplicates
                        + self.cents_rejected and self.dest_cents == self.cents_loaded)
            return rows_ok and dest_ok and cents_ok
        return rows_ok and dest_ok


def _amount(rec):
    return rec.amount_cents if rec.__class__.__name__ == "Invoice" else 0


def migrate_source(conn, spec, directory):
    rows = extract(spec, directory)
    records, rejects = standardise(spec, rows)
    rep = SourceReport(spec.contract_id, spec.entity, read=len(rows), reject_reasons={})

    # explicit deduplication / conflict handling on the key
    groups = {}
    for n, rec in records:
        groups.setdefault(rec.key, []).append((n, rec))
    keep = {}
    for key, items in groups.items():
        first = items[0][1]
        if all(r == first for _, r in items):
            keep[key] = first
            for _, r in items[1:]:
                rep.duplicates += 1
                rep.cents_duplicates += _amount(r)
        else:
            for n, r in items:
                amt = _amount(r) if spec.entity == "invoice" else None
                rejects.append(Reject(spec.contract_id, spec.entity, n, "KEY_CONFLICT", amt))

    rejects.sort(key=lambda r: r.row_no)
    rep.rejected = len(rejects)
    for r in rejects:
        rep.reject_reasons[r.reason] = rep.reject_reasons.get(r.reason, 0) + 1
        if spec.entity == "invoice":
            if r.amount_cents is None:
                rep.unparsed_amount_rows += 1
            else:
                rep.cents_rejected += r.amount_cents
    rep.loaded = len(keep)
    rep.cents_loaded = sum(_amount(r) for r in keep.values())
    rep.cents_read = rep.cents_loaded + rep.cents_duplicates + rep.cents_rejected

    table = "tickets" if spec.entity == "ticket" else "invoices"
    with conn:  # one transaction per source
        existing = {r[1]: r for r in conn.execute(
            f"SELECT * FROM {table} WHERE contract_id=?", (spec.contract_id,))}
        new = {}
        for rec in keep.values():
            new[rec.key[1]] = _row(rec)
        for k, row in new.items():
            old = existing.get(k)
            if old is None:
                rep.inserted += 1
            elif old == row:
                rep.unchanged += 1
            else:
                rep.updated += 1
        stale = [k for k in existing if k not in new]
        rep.removed = len(stale)
        conn.execute(f"DELETE FROM {table} WHERE contract_id=?", (spec.contract_id,))
        width = len(next(iter(new.values()))) if new else 0
        if new:
            conn.executemany(
                f"INSERT INTO {table} VALUES ({','.join('?' * width)})", list(new.values()))
        conn.execute("DELETE FROM rejects WHERE contract_id=? AND entity=?",
                     (spec.contract_id, spec.entity))
        conn.executemany(
            "INSERT INTO rejects VALUES (?,?,?,?,?,?)",
            [(r.contract_id, r.entity, r.row_no, r.reason, r.amount_cents, MAPPING_VERSION)
             for r in rejects])
        rep.dest_rows = conn.execute(
            f"SELECT COUNT(*) FROM {table} WHERE contract_id=?", (spec.contract_id,)).fetchone()[0]
        if spec.entity == "invoice":
            rep.dest_cents = conn.execute(
                "SELECT COALESCE(SUM(amount_cents),0) FROM invoices WHERE contract_id=?",
                (spec.contract_id,)).fetchone()[0]
    return rep


def migrate(conn, directory, specs=ALL_SPECS):
    return [migrate_source(conn, s, directory) for s in specs]
