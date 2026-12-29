"""Versioned source-to-destination migration with explicit dedup, rejects and
reconciliation. Destination: SQLite. Re-running on the same sources changes nothing.

Rules (documented in docs/etl-migration.md):

* Keys: a DMR value is (permit, outfall, limit set, parameter, monitoring location,
  statistical base, value type, period end); an OSHA summary is (establishment, year).
* Identical rows with the same key: the first is kept, the rest are ``duplicates``.
* EPA writes one row per value *and violation*: a value with two violations comes
  twice, identical except for the violation. Those rows are ``merged`` into one value
  that keeps both violation codes.
* Same key with any other difference: every copy is rejected as ``KEY_CONFLICT``.
* A source is a full snapshot: destination rows missing from it are ``removed``.
* Reconciliation: read = loaded + duplicates + merged + rejected, and the destination
  holds exactly the loaded rows.
"""
import dataclasses
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Tuple

from . import sources as S
from .etl import DmrValue, Reject, read_csv, require_columns, standardise

MAPPING_VERSION = "map-v2"
DATA = Path(__file__).resolve().parents[2] / "data"
SOURCE_FILES = {
    "epa_dmr": "epa_dmr_nv_fy2013_2019_sanitary.csv.gz",
    "osha_300a": "osha_300a_2019_naics2213.csv",
}
SOURCE_COLUMNS = {"epa_dmr": S.DMR_COLUMNS, "osha_300a": S.OSHA_COLUMNS}
TABLES = {"epa_dmr": "dmr_values", "osha_300a": "safety_summaries"}
KEY_LENGTH = {"epa_dmr": 8, "osha_300a": 2}

SCHEMA = """
CREATE TABLE IF NOT EXISTS dmr_values (
  permit TEXT NOT NULL, outfall TEXT NOT NULL, limit_set TEXT NOT NULL,
  parameter_code TEXT NOT NULL, location TEXT NOT NULL, stat_base TEXT NOT NULL,
  value_type TEXT NOT NULL, period_end TEXT NOT NULL, parameter TEXT NOT NULL,
  limit_type TEXT NOT NULL, limit_op TEXT NOT NULL, limit_value TEXT, unit TEXT NOT NULL,
  value_op TEXT NOT NULL, value TEXT, nodi TEXT NOT NULL, received_on TEXT,
  days_late INTEGER NOT NULL, violations TEXT NOT NULL, mapping_version TEXT NOT NULL,
  PRIMARY KEY (permit, outfall, limit_set, parameter_code, location, stat_base,
               value_type, period_end));
CREATE TABLE IF NOT EXISTS safety_summaries (
  establishment TEXT NOT NULL, year INTEGER NOT NULL, state TEXT NOT NULL,
  naics TEXT NOT NULL, size INTEGER NOT NULL, employees INTEGER NOT NULL,
  hours INTEGER NOT NULL, deaths INTEGER NOT NULL, dafw_cases INTEGER NOT NULL,
  djtr_cases INTEGER NOT NULL, other_cases INTEGER NOT NULL, dafw_days INTEGER NOT NULL,
  mapping_version TEXT NOT NULL,
  PRIMARY KEY (establishment, year));
CREATE TABLE IF NOT EXISTS rejects (
  source TEXT NOT NULL, row_no INTEGER NOT NULL, reason TEXT NOT NULL,
  mapping_version TEXT NOT NULL, PRIMARY KEY (source, row_no));
"""


def connect(path: str = ":memory:") -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(SCHEMA)
    return conn


def _opt(v):
    return None if v is None else (v.isoformat() if hasattr(v, "isoformat") else str(v))


def _key(row: Tuple, n: int) -> Tuple:
    return tuple(row[:n])


def to_row(rec) -> Tuple:
    if isinstance(rec, DmrValue):
        return rec.key + (rec.parameter, rec.limit_type, rec.limit_op, _opt(rec.limit),
                          rec.unit, rec.value_op, _opt(rec.value), rec.nodi, _opt(rec.received_on),
                          rec.days_late, ",".join(sorted(rec.violations)), MAPPING_VERSION)
    return (rec.establishment, rec.year, rec.state, rec.naics, rec.size, rec.employees,
            rec.hours, rec.deaths, rec.dafw_cases, rec.djtr_cases, rec.other_cases,
            rec.dafw_days, MAPPING_VERSION)


@dataclass
class SourceReport:
    source: str
    read: int = 0
    loaded: int = 0
    duplicates: int = 0
    merged: int = 0
    rejected: int = 0
    inserted: int = 0
    updated: int = 0
    unchanged: int = 0
    removed: int = 0
    dest_rows: int = 0
    reject_reasons: Dict[str, int] = field(default_factory=dict)

    @property
    def reconciled(self) -> bool:
        return (self.read == self.loaded + self.duplicates + self.merged + self.rejected
                and self.dest_rows == self.loaded)


def _without_violations(rec):
    return dataclasses.replace(rec, violations=frozenset()) if isinstance(rec, DmrValue) else rec


def deduplicate(source: str, records, rep: SourceReport) -> Tuple[Dict, List[Reject]]:
    groups: Dict[Tuple, List] = {}
    for n, rec in records:
        groups.setdefault(rec.key, []).append((n, rec))
    keep, conflicts = {}, []
    for key, items in groups.items():
        first = items[0][1]
        if all(r == first for _, r in items):
            keep[key] = first
            rep.duplicates += len(items) - 1
        elif all(_without_violations(r) == _without_violations(first) for _, r in items):
            union = frozenset().union(*(r.violations for _, r in items))
            keep[key] = dataclasses.replace(first, violations=union)
            rep.merged += len(items) - 1
        else:
            conflicts += [Reject(source, n, "KEY_CONFLICT") for n, _ in items]
    return keep, conflicts


def migrate_source(conn: sqlite3.Connection, source: str, path) -> SourceReport:
    rows = read_csv(path)
    require_columns(rows, SOURCE_COLUMNS[source], str(path))
    records, rejects = standardise(source, rows)
    rep = SourceReport(source, read=len(rows))
    keep, conflicts = deduplicate(source, records, rep)
    rejects = sorted(rejects + conflicts, key=lambda r: r.row_no)
    rep.rejected = len(rejects)
    for r in rejects:
        rep.reject_reasons[r.reason] = rep.reject_reasons.get(r.reason, 0) + 1
    rep.loaded = len(keep)

    table = TABLES[source]
    new = [to_row(rec) for rec in keep.values()]
    key_len = KEY_LENGTH[source]
    with conn:  # one transaction per source
        existing = {tuple(r[:key_len]): r for r in conn.execute(f"SELECT * FROM {table}")}
        for row in new:
            old = existing.get(_key(row, key_len))
            if old is None:
                rep.inserted += 1
            elif tuple(old) == row:
                rep.unchanged += 1
            else:
                rep.updated += 1
        new_keys = {_key(row, key_len) for row in new}
        rep.removed = sum(1 for k in existing if k not in new_keys)
        conn.execute(f"DELETE FROM {table}")
        if new:
            conn.executemany(f"INSERT INTO {table} VALUES ({','.join('?' * len(new[0]))})",
                             new)
        conn.execute("DELETE FROM rejects WHERE source=?", (source,))
        conn.executemany("INSERT INTO rejects VALUES (?,?,?,?)",
                         [(r.source, r.row_no, r.reason, MAPPING_VERSION) for r in rejects])
        rep.dest_rows = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    return rep


def migrate(conn: sqlite3.Connection, directory=DATA, files=None) -> List[SourceReport]:
    files = files or SOURCE_FILES
    return [migrate_source(conn, s, Path(directory) / f) for s, f in files.items()]
