"""The eleven KPIs used to evaluate each contract administrator.

Each KPI is a ratio: numerator / denominator x factor. ``data_status`` says
where this case takes its figures from:

- ``public_data``: public data about each plant (K08: NACWA awards; K10 and K11:
  OSHA Form 300A).
- ``agency_data``: the annual financial report of the agency that runs the plant
  (K01 to K03). Where a report does not publish a figure, the row says why.
- ``no_public_data``: the operator's internal records, which no plant publishes; the
  KPI keeps its formula, frequency and goal, and each row says why it has no figure.

``op`` and ``threshold`` turn the goal into a test: the KPI meets its goal when
``value op threshold``. ``source_es`` and ``source_en`` say where the goal comes from.
K10 and K11 take the 2019 rate of the wastewater sector in the same OSHA file
(``sources.sector``); ``test_contract_kpis`` checks that the two numbers match it.
"""
from dataclasses import dataclass
from typing import Optional

PUBLIC = "public_data"
AGENCY = "agency_data"
NONE = "no_public_data"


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
BUDGET_ES = "Criterio del indicador: cumplir el presupuesto"
BUDGET_EN = "The indicator's own test: meet the budget"
FEMP_ES = ("PNNL, O&M Best Practices (guía del programa federal FEMP del Departamento de "
           "Energía de EE. UU.), tabla de KPIs")
FEMP_EN = "PNNL, O&M Best Practices (US Department of Energy FEMP guide), KPI tables"
OSHA_ES = ("OSHA Form 300A 2019: índice de los 101 establecimientos de aguas servidas "
           "(NAICS 221320) con 100.000 horas o más")
OSHA_EN = ("OSHA Form 300A 2019: rate of the 101 wastewater establishments (NAICS 221320) "
           "with 100,000 hours or more")

KPIS = (
    Kpi("K01", "Ingresos y costos", "Ingresos vs. presupuesto", "Revenue vs. budget",
        "Ingresos reales / ingresos presupuestados x 100",
        "Actual revenue / budgeted revenue x 100",
        "Mensual y acumulado", "Monthly and year to date",
        "100 % o más", "100 % or more", 100.0, "%", 100.0, AGENCY, ">=", BUDGET_ES, BUDGET_EN),
    Kpi("K02", "Ingresos y costos", "Costos vs. presupuesto", "Costs vs. budget",
        "Costos reales / costos presupuestados x 100",
        "Actual costs / budgeted costs x 100",
        "Mensual y acumulado", "Monthly and year to date",
        "100 % o menos", "100 % or less", 100.0, "%", 100.0, AGENCY, "<=", BUDGET_ES, BUDGET_EN),
    Kpi("K03", "Ingresos y costos", "Margen EBITDA vs. P&L del contrato",
        "EBITDA margin vs. contract P&L",
        "EBITDA / ingresos x 100",
        "EBITDA / revenue x 100",
        "Mensual y acumulado", "Monthly and year to date",
        "Margen del P&L replanteado de cada contrato",
        "Margin of each contract's restated P&L",
        100.0, "%", None, AGENCY, ">=", TRAINING_ES, TRAINING_EN),
    Kpi("K04", "Mantenimiento", "Cumplimiento del plan preventivo",
        "Preventive maintenance plan compliance",
        "Mantenciones preventivas ejecutadas / programadas x 100",
        "Preventive maintenance tasks done / scheduled x 100",
        "Mensual", "Monthly", "Sobre 90 %", "Above 90 %", 100.0, "%", 90.0, NONE, ">",
        "SMRP Best Practices, métrica 5.4.14 (PM y PdM), según Reliability Magazine",
        "SMRP Best Practices, metric 5.4.14 (PM and PdM), as cited by Reliability Magazine"),
    Kpi("K05", "Mantenimiento", "Disponibilidad de equipos críticos",
        "Critical equipment availability",
        "Horas disponibles / horas del período x 100",
        "Available hours / hours in the period x 100",
        "Mensual", "Monthly", "Sobre 90 %", "Above 90 %", 100.0, "%", 90.0, NONE, ">",
        FEMP_ES, FEMP_EN),
    Kpi("K06", "Mantenimiento", "Cierre de órdenes de trabajo", "Work order closure",
        "OT cerradas / OT creadas x 100",
        "Work orders closed / work orders created x 100",
        "Mensual", "Monthly", "Sobre 95 %", "Above 95 %", 100.0, "%", 95.0, NONE, ">",
        FEMP_ES + ": OT pendientes bajo 5 %", FEMP_EN + ": backlog below 5 %"),
    Kpi("K07", "Sistema de gestión integrado", "Cumplimiento del Plan de Normalización",
        "Management system normalisation plan compliance",
        "Promedio del cumplimiento de los tres componentes del plan, en %",
        "Average completion of the plan's three components, in %",
        "Mensual", "Monthly", "Sobre 90 %", "Above 90 %", 1.0, "%", 90.0, NONE, ">",
        TRAINING_ES, TRAINING_EN),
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
