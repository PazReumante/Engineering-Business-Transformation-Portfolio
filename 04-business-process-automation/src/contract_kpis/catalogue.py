"""The four KPIs of this case, with the codes they had in the original file.

The author's 2019 file had eleven KPIs, K01 to K11. This case keeps the four that
public data covers for every plant: K08 (samples within limits), K09 (findings
closure), K10 and K11 (safety). Finance (K01 to K03), maintenance (K04 to K06) and
the normalisation plan (K07) are internal records that no plant publishes, so they
are left out rather than shown empty.

Each KPI is a ratio: numerator / denominator x factor. ``data_status`` says
where this case takes its figures from:

- ``public_data``: public data about each plant (K08: NACWA awards; K10 and K11:
  OSHA Form 300A).
- ``public_data_pending``: public data about each plant, not loaded yet; each row says
  which source it waits for.

``op`` and ``threshold`` turn the goal into a test: the KPI meets its goal when
``value op threshold``. ``source_es`` and ``source_en`` say where the goal comes from.
K10 and K11 take the 2019 rate of the wastewater sector in the same OSHA file
(``sources.sector``); ``test_contract_kpis`` checks that the two numbers match it.
"""
from dataclasses import dataclass
from typing import Optional

PUBLIC = "public_data"
NONE = "public_data_pending"


@dataclass(frozen=True)
class Kpi:
    code: str
    axis_es: str
    name_es: str
    name_en: str
    formula_es: str
    formula_en: str
    frequency_es: str
    frequency_en: str
    goal_es: str
    goal_en: str
    factor: float
    unit: str
    threshold: Optional[float]
    data_status: str
    op: str = ">"
    source_es: str = ""
    source_en: str = ""

    def unit_en(self) -> str:
        return "per million hours" if self.unit == "por millón de horas" else self.unit

    def meets(self, value: float) -> bool:
        if self.threshold is None:
            raise ValueError(f"{self.code} has no numeric goal")
        return {">": value > self.threshold, ">=": value >= self.threshold,
                "<": value < self.threshold, "<=": value <= self.threshold}[self.op]


OPS = (">", ">=", "<", "<=")
SECTOR_K10 = 8.6     # 281 cases x 1,000,000 / 32,732,273 hours, 101 establishments
SECTOR_K11 = 438.9   # 14,365 days x 1,000,000 / 32,732,273 hours
TRAINING_ES = "Material de formación de la empresa para administradores de contrato"
TRAINING_EN = "The company's training material for contract administrators"
OSHA_ES = ("OSHA Form 300A 2019: índice de los 101 establecimientos de aguas servidas "
           "(NAICS 221320) con 100.000 horas o más")
OSHA_EN = ("OSHA Form 300A 2019: rate of the 101 wastewater establishments (NAICS 221320) "
           "with 100,000 hours or more")

KPIS = (
    Kpi("K08", "Sistema de gestión integrado", "Muestras dentro de norma",
        "Samples within limits",
        "Muestras dentro del límite / muestras analizadas x 100",
        "Samples within the limit / samples analysed x 100",
        "Mensual", "Monthly", "100 %", "100 %", 100.0, "%", 100.0, PUBLIC, ">=",
        "40 CFR 122.41(a): el permiso de descarga obliga a cumplir todas sus condiciones",
        "40 CFR 122.41(a): the discharge permit requires compliance with all its conditions"),
    Kpi("K09", "Sistema de gestión integrado", "Cierre de hallazgos", "Findings closure",
        "Hallazgos cerrados / hallazgos abiertos x 100; aparte, acciones abiertas por "
        "más de 60 días",
        "Findings closed / findings opened x 100; separately, actions open for more "
        "than 60 days",
        "Mensual", "Monthly",
        "100 % o más, sin acciones abiertas por más de 60 días",
        "100 % or more, with no action open for more than 60 days",
        100.0, "%", 100.0, NONE, ">=",
        "60 días: " + TRAINING_ES.lower() + "; 100 %: cerrar al menos lo que se abre",
        "60 days: " + TRAINING_EN[0].lower() + TRAINING_EN[1:] + "; 100 %: close at least "
        "what is opened"),
    Kpi("K10", "Seguridad", "Índice de frecuencia", "Frequency rate",
        "Casos con días perdidos x 1.000.000 / horas trabajadas",
        "Cases with days away x 1,000,000 / hours worked",
        "Anual (OSHA); mensual en 2019", "Annual (OSHA); monthly in 2019",
        "8,6 o menos (sector 2019)", "8.6 or less (2019 sector)",
        1_000_000.0, "por millón de horas", SECTOR_K10, PUBLIC, "<=", OSHA_ES, OSHA_EN),
    Kpi("K11", "Seguridad", "Índice de gravedad", "Severity rate",
        "Días perdidos x 1.000.000 / horas trabajadas",
        "Days away x 1,000,000 / hours worked",
        "Anual (OSHA); mensual en 2019", "Annual (OSHA); monthly in 2019",
        "438,9 o menos (sector 2019)", "438.9 or less (2019 sector)",
        1_000_000.0, "por millón de horas", SECTOR_K11, PUBLIC, "<=", OSHA_ES, OSHA_EN),
)

BY_CODE = {k.code: k for k in KPIS}
