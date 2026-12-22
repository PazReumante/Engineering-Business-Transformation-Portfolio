"""Today's pipeline: validate the inputs, build one long table, compute the KPIs.

One row per contract, KPI and period. A K09 of 0 of 0 (OSHA left no finding to close)
keeps its numerator and denominator and an empty value: there is no rate to compute.
A KPI without a published figure would keep its row with everything empty and
``source`` saying why; the gap is explained, never filled. Portfolio figures add numerators and denominators across
contracts, and never average the contract ratios.
"""
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

from . import agencies
from .catalogue import KPIS, NONE, PUBLIC
from .sources import CONTRACTS, Plant

PERIOD = "2019"
PORTFOLIO = "Portfolio"


@dataclass(frozen=True)
class Row:
    contract: str
    kpi: str
    period: str
    period_type: str
    numerator: Optional[int]
    denominator: Optional[int]
    value: Optional[float]
    unit: str
    data_status: str
    source: str
    source_es: str = ""


FIELDS = ("contract", "kpi", "period", "period_type", "numerator", "denominator",
          "value", "unit", "data_status", "source", "source_es")


def validate(plants: Sequence[Plant]) -> List[str]:
    """Return every problem found; an empty list means the inputs can be used."""
    issues = []
    seen = [p.contract for p in plants]
    for letter in CONTRACTS:
        if seen.count(letter) != 1:
            issues.append(f"contract {letter}: expected 1 plant, found {seen.count(letter)}")
    for p in plants:
        if p.contract not in CONTRACTS:
            issues.append(f"contract {p.contract}: not in the contract list")
        if p.hours <= 0:
            issues.append(f"contract {p.contract}: hours worked must be positive")
        if p.dafw_cases < 0 or p.dafw_days < 0:
            issues.append(f"contract {p.contract}: negative count")
        if p.dafw_days < p.dafw_cases:
            issues.append(f"contract {p.contract}: fewer days away than cases with days away")
    return issues


def _ratio(num: int, den: int, factor: float) -> float:
    return round(num * factor / den, 1)


def build(plants: Sequence[Plant], entries: Optional[Sequence[agencies.Entry]] = None) -> List[Row]:
    issues = validate(plants)
    if issues:
        raise ValueError("; ".join(issues))
    figures = agencies.figures(plants, agencies.read() if entries is None else entries)
    rows = []
    for letter in sorted(figures):
        for k in KPIS:
            e = figures[letter][k.code]
            kind = "annual"
            if e.has_figure:
                num, den = e.numerator or 0, e.denominator or 0
                value = None if e.no_findings else _ratio(num, den, k.factor)
                rows.append(Row(letter, k.code, PERIOD, kind, num, den, value,
                                k.unit_en(), k.data_status, e.note_en, e.note_es))
            else:
                rows.append(Row(letter, k.code, PERIOD, kind, None, None, None, k.unit_en(), NONE,
                                e.note_en, e.note_es))
    return rows


def portfolio(rows: Sequence[Row]) -> List[Row]:
    """Sum of numerators over sum of denominators, per plant KPI with data."""
    out = []
    for k in KPIS:
        if k.data_status != PUBLIC:
            continue
        mine = [r for r in rows if r.kpi == k.code and r.numerator is not None]
        if not mine:
            continue
        num = sum(r.numerator or 0 for r in mine)
        den = sum(r.denominator or 0 for r in mine)
        out.append(Row(PORTFOLIO, k.code, PERIOD, mine[0].period_type, num, den,
                       _ratio(num, den, k.factor), k.unit_en(), k.data_status,
                       f"sum of contracts {', '.join(r.contract for r in mine)}",
                       f"suma de los contratos {', '.join(r.contract for r in mine)}"))
    return out


def write_csv(rows: Sequence[Row], path: Path) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(FIELDS)
        for r in rows:
            writer.writerow(["" if getattr(r, c) is None else getattr(r, c) for c in FIELDS])
