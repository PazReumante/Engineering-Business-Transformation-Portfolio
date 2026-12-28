"""ETL: read the two public sources and standardise them into canonical records.

The sources differ in almost everything: EPA writes one row per required value
and violation, with US dates (MM/DD/YYYY), decimals such as ``.20000001`` and
operator codes; OSHA writes one row per establishment and year, with every count
as a decimal (``17.00``). ``standardise`` turns raw rows into typed records plus
explicit rejects, each with its reason and row number.
"""
import csv
import datetime as dt
import gzip
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Dict, FrozenSet, List, Optional, Tuple

from . import sources as S

Row = Dict[str, str]


@dataclass(frozen=True)
class DmrValue:
    """One value a permit had to report for one monitoring period."""
    permit: str
    outfall: str
    limit_set: str
    parameter_code: str
    parameter: str
    location: str
    stat_base: str
    value_type: str
    period_end: dt.date
    limit_type: str
    limit_op: str
    limit: Optional[Decimal]
    unit: str
    value_op: str
    value: Optional[Decimal]
    nodi: str
    received_on: Optional[dt.date]
    days_late: int
    violations: FrozenSet[str]

    @property
    def key(self) -> Tuple:
        return (self.permit, self.outfall, self.limit_set, self.parameter_code, self.location,
                self.stat_base, self.value_type, self.period_end.isoformat())


@dataclass(frozen=True)
class SafetySummary:
    """One establishment's Form 300A summary for one year."""
    establishment: str
    state: str
    naics: str
    size: int
    year: int
    employees: int
    hours: int
    deaths: int
    dafw_cases: int
    djtr_cases: int
    other_cases: int
    dafw_days: int

    @property
    def key(self) -> Tuple:
        return (self.establishment, str(self.year))


@dataclass(frozen=True)
class Reject:
    source: str
    row_no: int
    reason: str


class RowError(Exception):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


# ---------------------------------------------------------------- extraction
def read_csv(path, encoding: str = "utf-8") -> List[Tuple[int, Row]]:
    """Return ``[(row_no, row)]``; ``row_no`` is the 1-based data row. Reads ``.gz`` too."""
    if str(path).endswith(".gz"):
        with gzip.open(path, "rb") as fh:
            raw = fh.read()
    else:
        with open(path, "rb") as fh:
            raw = fh.read()
    try:
        text = raw.decode(encoding)
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    reader = csv.DictReader(io.StringIO(text, newline=""))
    return [(n, {k: (v or "").strip() for k, v in r.items()}) for n, r in enumerate(reader, 1)]


def require_columns(rows: List[Tuple[int, Row]], columns, name: str) -> None:
    if rows:
        missing = [c for c in columns if c not in rows[0][1]]
        if missing:
            raise ValueError(f"{name}: missing columns {missing}")


# ------------------------------------------------------------------- parsing
def parse_date(text: str, fmt: str = S.DMR_DATE_FORMAT) -> dt.date:
    if not text:
        raise RowError("MISSING_DATE")
    try:
        return dt.datetime.strptime(text, fmt).date()
    except ValueError as err:
        raise RowError("BAD_DATE") from err


def parse_decimal(text: str) -> Optional[Decimal]:
    if text == "":
        return None
    try:
        d = Decimal(text)
    except InvalidOperation as err:
        raise RowError("BAD_NUMBER") from err
    if not d.is_finite():
        raise RowError("BAD_NUMBER")
    return d


def parse_count(text: str) -> int:
    """OSHA counts come as ``17.00``: they must be whole and not negative."""
    d = parse_decimal(text)
    if d is None:
        raise RowError("MISSING_NUMBER")
    if d != d.to_integral_value():
        raise RowError("NOT_WHOLE_NUMBER")
    if d < 0:
        raise RowError("NEGATIVE_NUMBER")
    return int(d)


# ------------------------------------------------------------------ EPA rows
def _dmr(r: Row) -> DmrValue:
    for col in ("EXTERNAL_PERMIT_NMBR", "PARAMETER_CODE", "STATISTICAL_BASE_CODE"):
        if not r[col]:
            raise RowError("MISSING_KEY")
    period_end = parse_date(r["MONITORING_PERIOD_END_DATE"])
    limit = parse_decimal(r["LIMIT_VALUE_STANDARD_UNITS"])
    op = r["LIMIT_VALUE_QUALIFIER_CODE"]
    if (limit is None) != (op == "") or (op and op not in S.LIMIT_OPERATORS):
        raise RowError("LIMIT_WITHOUT_OPERATOR")
    if r["LIMIT_TYPE_CODE"] not in S.LIMIT_TYPES:
        raise RowError("UNKNOWN_LIMIT_TYPE")
    value = parse_decimal(r["DMR_VALUE_STANDARD_UNITS"])
    nodi = r["NODI_CODE"]
    if nodi and nodi not in S.NODI_CODES:
        raise RowError("UNKNOWN_NODI")
    if value is not None and nodi:
        raise RowError("VALUE_AND_NODI")
    violation = r["VIOLATION_CODE"]
    if violation and violation not in S.VIOLATIONS:
        raise RowError("UNKNOWN_VIOLATION")
    received = parse_date(r["VALUE_RECEIVED_DATE"]) if r["VALUE_RECEIVED_DATE"] else None
    late = parse_decimal(r["DAYS_LATE"])
    if late is not None and (late < 0 or late != late.to_integral_value()):
        raise RowError("BAD_DAYS_LATE")
    return DmrValue(
        r["EXTERNAL_PERMIT_NMBR"], r["PERM_FEATURE_NMBR"], r["LIMIT_SET_DESIGNATOR"],
        r["PARAMETER_CODE"], r["PARAMETER_DESC"], r["MONITORING_LOCATION_CODE"],
        r["STATISTICAL_BASE_CODE"], r["LIMIT_VALUE_TYPE_CODE"], period_end,
        r["LIMIT_TYPE_CODE"], op, limit, r["STANDARD_UNIT_DESC"],
        r["DMR_VALUE_QUALIFIER_CODE"], value, nodi, received,
        int(late) if late is not None else 0,
        frozenset({violation}) if violation else frozenset(),
    )


# ----------------------------------------------------------------- OSHA rows
def _osha(r: Row) -> SafetySummary:
    est = parse_decimal(r["establishment_id"])
    if est is None or est != est.to_integral_value() or not r["state"]:
        raise RowError("MISSING_KEY")
    naics = parse_count(r["naics_code"])
    size = parse_count(r["size"])
    if size not in S.SIZE_MAX_EMPLOYEES:
        raise RowError("UNKNOWN_SIZE")
    rec = SafetySummary(
        str(int(est)), r["state"], str(naics), size, parse_count(r["year_filing_for"]),
        parse_count(r["annual_average_employees"]), parse_count(r["total_hours_worked"]),
        parse_count(r["total_deaths"]), parse_count(r["total_dafw_cases"]),
        parse_count(r["total_djtr_cases"]), parse_count(r["total_other_cases"]),
        parse_count(r["total_dafw_days"]),
    )
    if rec.hours <= 0:
        raise RowError("NO_HOURS")
    most = S.SIZE_MAX_EMPLOYEES[size]
    if most is not None and rec.hours > most * S.HOURS_PER_YEAR:
        raise RowError("HOURS_ABOVE_SIZE_LIMIT")
    return rec


BUILDERS = {"epa_dmr": _dmr, "osha_300a": _osha}


def standardise(source: str, rows: List[Tuple[int, Row]]):
    """Return ``(records, rejects)``; every input row ends in exactly one list."""
    build = BUILDERS[source]
    records, rejects = [], []
    for n, row in rows:
        try:
            records.append((n, build(row)))
        except RowError as err:
            rejects.append(Reject(source, n, err.reason))
    return records, rejects
