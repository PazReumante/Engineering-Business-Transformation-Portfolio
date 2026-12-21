"""Public figures for K01 to K09: each agency's 2019 annual report and the NACWA awards.

``contract-kpi-scorecard/data/agencies_2019.csv`` holds one row per contract and KPI,
K01 to K09. A row gives a numerator and a denominator with the source of both, or no
figure and the reason it is missing:

- K01 to K03 come from the annual financial report of the public agency that runs the
  plant. They are agency figures, not plant figures. Contracts A and E share an agency,
  so they carry the same figures.
- K08 comes from the NACWA Peak Performance Awards 2020, which cover 2019: Gold means
  no permit violation in the year, Platinum means 100 % compliance for five years or more.
  Both are recorded as 12 of 12 months within the permit's limits.
- K04 to K07 and K09 are the operator's internal records; no plant publishes them.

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

REASONS: Dict[str, Tuple[str, str]] = {
    "operator_internal": (
        "Registro interno del operador: ninguna planta lo publica",
        "Operator's internal record: no plant publishes it"),
    "no_budget_comparison": (
        "El informe anual de la agencia no publica esta cifra frente a su presupuesto",
        "The agency's annual report does not publish this figure against its budget"),
    "no_operating_statement": (
        "La agencia informa como fondo de gobierno, sin estado de resultados operacional "
        "para calcular el EBITDA",
        "The agency reports as a government fund, with no operating statement to compute "
        "EBITDA from"),
    "depreciation_not_itemised": (
        "El informe de la ciudad no da la depreciación del fondo de alcantarillado de 2019, "
        "solo un porcentaje promedio",
        "The city's report gives no 2019 depreciation for the sewer fund, only an average share"),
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
            if (e.denominator or 0) <= 0:
                issues.append(f"{where}: denominator must be positive")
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
    """Every KPI of every contract: K01 to K09 from ``entries``, K10 and K11 from OSHA."""
    out: Figures = {letter: {} for letter in CONTRACTS}
    for e in entries:
        out[e.contract][e.kpi] = e
    for p in plants:
        es = f"OSHA Form 300A 2019, establecimiento {p.establishment_id}"
        en = f"OSHA ITA Form 300A, CY2019, establishment {p.establishment_id}"
        out[p.contract]["K10"] = Entry(p.contract, "K10", p.dafw_cases, p.hours, es, en)
        out[p.contract]["K11"] = Entry(p.contract, "K11", p.dafw_days, p.hours, es, en)
    return {letter: {k.code: out[letter][k.code] for k in KPIS} for letter in CONTRACTS}


# Contract letter -> (agency, report read for K01 to K03, in Spanish, its address). Contracts A and E
# share one agency. D's report was read too: its rows say why it gives no figure.
AGENCIES: Dict[str, Tuple[str, str, str]] = {
    "A": ("Metropolitan Water Reclamation District of Greater Chicago (MWRD)",
          "Informe financiero anual 2019 (CAFR)", "https://mwrd.org/media/1249"),
    "B": ("Orange County Sanitation District (OCSD)", "Informe financiero anual (CAFR), año fiscal 2018-19",
          "https://ocauditor.gov/wp-content/uploads/2019/12/OC-Sanitation-District-CAFR-6-30-19.pdf"),
    "C": ("Sanitation Districts of Los Angeles County (LACSD)", "Informe financiero anual (CAFR), año fiscal 2018-19",
          "https://lacsd.org/home/showpublisheddocument/2656/637690477768500000"),
    "D": ("City of Los Angeles, Sewer System (LA Sanitation)", "Informe financiero anual (CAFR), año fiscal 2019",
          "https://controller.lacity.gov/reports/cafr-2019"),
    "E": ("Metropolitan Water Reclamation District of Greater Chicago (MWRD)",
          "Informe financiero anual 2019 (CAFR)", "https://mwrd.org/media/1249"),
    "F": ("Metropolitan Council Environmental Services (MCES)",
          "Informe financiero anual 2019 (CAFR)", "https://www.lrl.mn.gov/docs/2020/Other/200907.pdf"),
    "G": ("Upper Occoquan Service Authority (UOSA)", "Informe financiero anual (CAFR), año fiscal 2019",
          "https://uosa.org/wp-content/uploads/2021/05/CAFR-2019.pdf"),
}
NACWA = ("https://www.nacwa.org/docs/default-source/awards-library/peak/peak-annual/2020-peak-gold-winners.pdf",
         "https://www.nacwa.org/docs/default-source/awards-library/peak/peak-annual/2020-peak-platinum-winners.pdf")
