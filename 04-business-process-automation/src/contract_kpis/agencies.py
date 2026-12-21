"""Public figures for K08 and K09, one row per contract and KPI.

``contract-kpi-scorecard/data/agencies_2019.csv`` gives a numerator and a denominator
with the source of both, or no figure and the reason it is missing:

- K08 comes from the NACWA Peak Performance Awards 2020, which cover 2019: Gold means
  no permit violation in the year, Platinum means 100 % compliance for five years or more.
  Both are recorded as 12 of 12 months within the permit's limits.
- K09 comes from the OSHA inspections of the same establishment opened from 2015 to
  2019: current citation items in closed cases over current citation items issued. A
  plant that OSHA left no finding to close is recorded as 0 of 0 and shown as
  ``NO_FINDINGS``: it has a figure, but no rate and no pass or fail.

``figures`` adds K10 and K11 from the OSHA extract, so every KPI of every contract has
one ``Entry``.
"""
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from .catalogue import KPIS
from .sources import CONTRACTS, Plant

FILE = Path(__file__).resolve().parents[2] / "contract-kpi-scorecard" / "data" / "agencies_2019.csv"
COLUMNS = ("contract", "kpi", "numerator", "denominator", "source_es", "source_en", "reason")
CODES = tuple(k.code for k in KPIS if k.code not in ("K10", "K11"))
ZERO_OK = ("K09",)   # KPIs where 0 of 0 is a real figure: nothing was found, so nothing to close
NO_FINDINGS = ("Sin hallazgos (0\u00a0de\u00a00)", "No findings (0 of 0)")  # no line break inside "0 de 0"

REASONS: Dict[str, Tuple[str, str]] = {
    "osha_inspections_pending": (
        "Inspecciones OSHA 2015 a 2019 de la planta: por cargar",
        "OSHA inspections of the plant, 2015 to 2019: not loaded yet"),
}


@dataclass(frozen=True)
class Entry:
    contract: str
    kpi: str
    numerator: Optional[int]
    denominator: Optional[int]
    source_es: str
    source_en: str
    reason: str = ""

    @property
    def has_figure(self) -> bool:
        return self.numerator is not None

    @property
    def no_findings(self) -> bool:
        """0 of 0: a figure with no rate, because there was nothing to close."""
        return self.has_figure and self.denominator == 0

    @property
    def note_es(self) -> str:
        return self.source_es if self.has_figure else REASONS[self.reason][0]

    @property
    def note_en(self) -> str:
        return self.source_en if self.has_figure else REASONS[self.reason][1]


Figures = Dict[str, Dict[str, Entry]]


def _number(text: str) -> Optional[int]:
    return int(text) if text.strip() else None


def validate(entries: Sequence[Entry]) -> List[str]:
    """Return every problem found; an empty list means the file can be used."""
    issues = []
    keys = [(e.contract, e.kpi) for e in entries]
    for letter in CONTRACTS:
        for code in CODES:
            if keys.count((letter, code)) != 1:
                issues.append(f"contract {letter} {code}: expected 1 row, found {keys.count((letter, code))}")
    for e in entries:
        where = f"contract {e.contract} {e.kpi}"
        if e.contract not in CONTRACTS or e.kpi not in CODES:
            issues.append(f"{where}: not a contract and KPI of this case")
        if (e.numerator is None) != (e.denominator is None):
            issues.append(f"{where}: numerator and denominator go together")
        if e.has_figure:
            num, den = e.numerator or 0, e.denominator or 0
            if den <= 0 and not (e.kpi in ZERO_OK and num == den == 0):
                issues.append(f"{where}: denominator must be positive"
                              + (", or 0 of 0" if e.kpi in ZERO_OK else ""))
            elif e.kpi in ZERO_OK and num > den:
                issues.append(f"{where}: more closed than issued")
            if not (e.source_es and e.source_en) or e.reason:
                issues.append(f"{where}: a figure needs its source and no reason")
        elif e.reason not in REASONS or e.source_es or e.source_en:
            issues.append(f"{where}: a row without figures needs a known reason and no source")
    return issues


def read(path: Path = FILE) -> List[Entry]:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames or ()) != COLUMNS:
            raise ValueError(f"expected columns {', '.join(COLUMNS)}")
        entries = [Entry(r["contract"], r["kpi"], _number(r["numerator"]), _number(r["denominator"]),
                         r["source_es"], r["source_en"], r["reason"]) for r in reader]
    issues = validate(entries)
    if issues:
        raise ValueError("; ".join(issues))
    return entries


def figures(plants: Sequence[Plant], entries: Sequence[Entry]) -> Figures:
    """Every KPI of every contract: K08 and K09 from ``entries``, K10 and K11 from OSHA."""
    out: Figures = {letter: {} for letter in CONTRACTS}
    for e in entries:
        out[e.contract][e.kpi] = e
    for p in plants:
        es = f"OSHA Form 300A 2019, establecimiento {p.establishment_id}"
        en = f"OSHA ITA Form 300A, CY2019, establishment {p.establishment_id}"
        out[p.contract]["K10"] = Entry(p.contract, "K10", p.dafw_cases, p.hours, es, en)
        out[p.contract]["K11"] = Entry(p.contract, "K11", p.dafw_days, p.hours, es, en)
    return {letter: {k.code: out[letter][k.code] for k in KPIS} for letter in CONTRACTS}


NACWA = ("https://www.nacwa.org/docs/default-source/awards-library/peak/peak-annual/2020-peak-gold-winners.pdf",
         "https://www.nacwa.org/docs/default-source/awards-library/peak/peak-annual/2020-peak-platinum-winners.pdf")
