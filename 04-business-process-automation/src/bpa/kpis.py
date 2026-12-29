"""KPI calculation per docs/kpi-dictionary.md (v1.0): KPI-01 to KPI-06.

Ratios aggregate as sum(numerators) / sum(denominators) (dictionary section 4),
never as an average of ratios. Everything is exact (integers and Fractions);
rounding happens only in ``present``. A KPI whose denominator is 0 is not emitted.
"""
import datetime as dt
import sqlite3
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Callable, Dict, Iterable, List, Tuple

from . import sources as S

DICTIONARY_VERSION = "1.0"
PER_MILLION_HOURS = 1_000_000

EPA_KPIS = (
    ("KPI-01", "Effluent limit compliance", "%"),
    ("KPI-02", "On-time reporting", "%"),
    ("KPI-03", "Measurement coverage", "%"),
)
OSHA_KPIS = (
    ("KPI-04", "Lost-time case frequency", "cases per 1,000,000 h"),
    ("KPI-05", "Lost-time severity", "days per 1,000,000 h"),
    ("KPI-06", "Recordable case frequency", "cases per 1,000,000 h"),
)
NAMES = {k: (name, unit) for k, name, unit in EPA_KPIS + OSHA_KPIS}


@dataclass(frozen=True)
class Kpi:
    kpi: str
    source: str
    scope_type: str     # plant | naics | portfolio
    scope: str
    period: str
    numerator: int
    denominator: int

    @property
    def value(self) -> Fraction:
        factor = 100 if NAMES[self.kpi][1] == "%" else PER_MILLION_HOURS
        return Fraction(self.numerator, self.denominator) * factor

    def present(self) -> str:
        """One decimal, rounded half up from the exact value."""
        v = self.value
        return str((Decimal(v.numerator) / Decimal(v.denominator))
                   .quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def fiscal_year(day: dt.date) -> str:
    """US federal fiscal year: October to September, named after the year it ends."""
    return f"FY{day.year + 1 if day.month >= 10 else day.year}"


# ------------------------------------------------------------------ EPA KPIs
def _epa_rows(conn: sqlite3.Connection) -> List[Tuple]:
    return conn.execute(
        "SELECT permit, period_end, limit_type, limit_value, value, nodi, days_late, violations "
        "FROM dmr_values").fetchall()


def _epa_tests(row) -> Dict[str, Tuple[bool, bool]]:
    """Return ``{kpi: (in denominator, in numerator)}`` for one DMR value."""
    _, _, limit_type, limit, value, nodi, days_late, violations = row
    viol = set(violations.split(",")) if violations else set()
    limited = limit_type == "ENF" and limit is not None and value is not None
    required = nodi not in S.NODI_NOT_REQUIRED
    return {
        "KPI-01": (limited, limited and S.EFFLUENT_VIOLATION not in viol),
        "KPI-02": (True, days_late == 0 and not (viol & S.NON_RECEIPT)
                   and (value is not None or nodi != "")),
        "KPI-03": (required, required and (value is not None or nodi in S.NODI_ANALYSED)),
    }


def _accumulate(items: Iterable[Tuple[str, str, str, bool, bool]]):
    acc: Dict[Tuple[str, str, str], List[int]] = {}
    for kpi, scope, period, in_den, in_num in items:
        if in_den:
            cell = acc.setdefault((kpi, scope, period), [0, 0])
            cell[0] += int(in_num)
            cell[1] += 1
    return acc


def compute_epa(conn: sqlite3.Connection) -> List[Kpi]:
    items = []
    for row in _epa_rows(conn):
        fy = fiscal_year(dt.date.fromisoformat(row[1]))
        for kpi, (in_den, in_num) in _epa_tests(row).items():
            items.append((kpi, row[0], fy, in_den, in_num))
    acc = _accumulate(items)
    out = [Kpi(k, "epa_dmr", "plant", scope, period, n, d)
           for (k, scope, period), (n, d) in sorted(acc.items())]
    return out + _portfolio(out, "epa_dmr")


# ----------------------------------------------------------------- OSHA KPIs
OSHA_NUMERATORS: Dict[str, Callable[[Tuple], int]] = {
    "KPI-04": lambda r: r[3],
    "KPI-05": lambda r: r[4],
    "KPI-06": lambda r: r[3] + r[5] + r[6],
}


def compute_osha(conn: sqlite3.Connection) -> List[Kpi]:
    rows = conn.execute(
        "SELECT establishment, year, naics, dafw_cases, dafw_days, djtr_cases, other_cases, "
        "hours FROM safety_summaries ORDER BY CAST(establishment AS INTEGER)").fetchall()
    out = []
    for kpi, num in OSHA_NUMERATORS.items():
        for r in rows:
            out.append(Kpi(kpi, "osha_300a", "plant", r[0], str(r[1]), num(r), r[7]))
        groups: Dict[Tuple[str, str], List[int]] = {}
        for r in rows:
            cell = groups.setdefault((r[2], str(r[1])), [0, 0])
            cell[0] += num(r)
            cell[1] += r[7]
        out += [Kpi(kpi, "osha_300a", "naics", naics, year, n, d)
                for (naics, year), (n, d) in sorted(groups.items())]
    return out + _portfolio([k for k in out if k.scope_type == "plant"], "osha_300a")


def _portfolio(parts: List[Kpi], source: str) -> List[Kpi]:
    acc: Dict[Tuple[str, str], List[int]] = {}
    for k in parts:
        cell = acc.setdefault((k.kpi, k.period), [0, 0])
        cell[0] += k.numerator
        cell[1] += k.denominator
    return [Kpi(kpi, source, "portfolio", "PORTFOLIO", period, n, d)
            for (kpi, period), (n, d) in sorted(acc.items())]


def compute(conn: sqlite3.Connection) -> List[Kpi]:
    return compute_epa(conn) + compute_osha(conn)


# ------------------------------------------------------------- quality check
OPERATORS: Dict[str, Callable[[Decimal, Decimal], bool]] = {
    "<=": lambda v, lim: v <= lim, "<": lambda v, lim: v < lim,
    ">=": lambda v, lim: v >= lim, ">": lambda v, lim: v > lim,
    "=": lambda v, lim: v == lim,
}


def limit_check(conn: sqlite3.Connection) -> Dict[str, int]:
    """Recompute every enforceable limit and compare with EPA's effluent-violation flag."""
    out = {"agree": 0, "flag_only": 0, "recomputed_only": 0}
    for op, limit, value, violations in conn.execute(
            "SELECT limit_op, limit_value, value, violations FROM dmr_values "
            "WHERE limit_type='ENF' AND limit_value IS NOT NULL AND value IS NOT NULL"):
        exceeded = not OPERATORS[op](Decimal(value), Decimal(limit))
        flagged = S.EFFLUENT_VIOLATION in violations.split(",")
        if exceeded == flagged:
            out["agree"] += 1
        elif flagged:
            out["flag_only"] += 1
        else:
            out["recomputed_only"] += 1
    return out
