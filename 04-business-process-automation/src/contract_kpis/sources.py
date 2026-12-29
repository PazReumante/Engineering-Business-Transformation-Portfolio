"""Public safety data: OSHA Injury Tracking Application, Form 300A, calendar year 2019.

``select`` reads the national file published by OSHA (``ITA Data CY 2019.csv``,
about 84 MB, not committed) and keeps the seven establishments listed in
``CONTRACTS``. ``read_selected`` reads the committed extract.

``sector`` adds up the same file over every wastewater establishment (NAICS 221320)
with at least ``MIN_HOURS`` hours worked, leaving out the establishments of the
author's former employers (``bpa.extract.EXCLUDED_ESTABLISHMENTS``): the 100
establishments the seven plants were chosen from. Its rates are the goals of K10 and K11.
"""
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List

from bpa.extract import EXCLUDED_ESTABLISHMENTS

# Contract letter -> OSHA establishment_id. Seven wastewater treatment plants
# (NAICS 221320) that report to OSHA as a single plant, chosen by hand among the
# 100 wastewater establishments with at least 100,000 hours worked in 2019.
CONTRACTS: Dict[str, str] = {
    "A": "300468",
    "B": "311380",
    "C": "307628",
    "D": "568070",
    "E": "300454",
    "F": "426573",
    "G": "558567",
}

COLUMNS = (
    "establishment_id", "establishment_name", "company_name", "city", "state",
    "zip_code", "naics_code", "year_filing_for", "annual_average_employees",
    "total_hours_worked", "total_deaths", "total_dafw_cases", "total_djtr_cases",
    "total_other_cases", "total_dafw_days",
)

MIN_HOURS = 100_000
SECTOR_COLUMNS = ("establishments", "total_hours_worked", "total_dafw_cases", "total_dafw_days")

INTEGER_COLUMNS = (
    "establishment_id", "naics_code", "year_filing_for", "annual_average_employees",
    "total_hours_worked", "total_deaths", "total_dafw_cases", "total_djtr_cases",
    "total_other_cases", "total_dafw_days",
)


@dataclass(frozen=True)
class Plant:
    contract: str
    establishment_id: str
    name: str
    city: str
    state: str
    hours: int
    dafw_cases: int
    dafw_days: int


def _integer(text: str) -> str:
    """OSHA writes counts as '587.00'; keep them as whole-number text."""
    value = float(text) if text.strip() else 0.0
    if value != int(value):
        raise ValueError(f"expected a whole number, got {text!r}")
    return str(int(value))


def select(rows: Iterable[Dict[str, str]]) -> List[Dict[str, str]]:
    """Keep the rows of the seven contract plants, with the published columns only."""
    wanted = set(CONTRACTS.values())
    out = []
    for row in rows:
        if _integer(row["establishment_id"]) not in wanted:
            continue
        clean = {c: row[c].strip() for c in COLUMNS}
        for c in INTEGER_COLUMNS:
            clean[c] = _integer(clean[c])
        out.append(clean)
    found = {r["establishment_id"] for r in out}
    missing = wanted - found
    if missing or len(out) != len(wanted):
        raise ValueError(f"expected one row per plant; missing {sorted(missing)}")
    out.sort(key=lambda r: list(CONTRACTS.values()).index(r["establishment_id"]))
    return out


def select_file(src: Path, dst: Path) -> int:
    """Write the extract from OSHA's national CSV (read as latin-1, as published)."""
    with open(src, newline="", encoding="latin-1") as f:
        rows = select(csv.DictReader(f))
    with open(dst, "w", newline="", encoding="utf-8") as g:
        writer = csv.DictWriter(g, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def read_selected(path: Path) -> List[Plant]:
    by_id = {v: k for k, v in CONTRACTS.items()}
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    plants = [Plant(by_id[r["establishment_id"]], r["establishment_id"],
                    r["establishment_name"], r["city"], r["state"],
                    int(r["total_hours_worked"]), int(r["total_dafw_cases"]),
                    int(r["total_dafw_days"])) for r in rows]
    return sorted(plants, key=lambda p: p.contract)


@dataclass(frozen=True)
class Sector:
    establishments: int
    hours: int
    dafw_cases: int
    dafw_days: int


def sector(rows: Iterable[Dict[str, str]]) -> Sector:
    """Totals of the wastewater establishments with at least MIN_HOURS hours worked."""
    n = hours = cases = days = 0
    for row in rows:
        if _integer(row["naics_code"]) != "221320":
            continue
        if _integer(row["establishment_id"]) in EXCLUDED_ESTABLISHMENTS:
            continue
        worked = int(_integer(row["total_hours_worked"]))
        if worked < MIN_HOURS:
            continue
        n += 1
        hours += worked
        cases += int(_integer(row["total_dafw_cases"]))
        days += int(_integer(row["total_dafw_days"]))
    if n == 0:
        raise ValueError("no wastewater establishment with enough hours")
    return Sector(n, hours, cases, days)


def sector_file(src: Path, dst: Path) -> Sector:
    """Write the sector totals from OSHA's national CSV (read as latin-1, as published)."""
    with open(src, newline="", encoding="latin-1") as f:
        totals = sector(csv.DictReader(f))
    with open(dst, "w", newline="", encoding="utf-8") as g:
        writer = csv.writer(g, lineterminator="\n")
        writer.writerow(SECTOR_COLUMNS)
        writer.writerow([totals.establishments, totals.hours, totals.dafw_cases, totals.dafw_days])
    return totals


def read_sector(path: Path) -> Sector:
    with open(path, newline="", encoding="utf-8") as f:
        row = next(csv.DictReader(f))
    return Sector(*(int(row[c]) for c in SECTOR_COLUMNS))
