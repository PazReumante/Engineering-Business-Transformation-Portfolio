"""The eleven KPIs used to evaluate each contract administrator.

Each KPI is a ratio: numerator / denominator x factor. ``data_status`` says
whether this case has real figures for it:

- ``public_data``: computed from public data in this case (OSHA Form 300A).
- ``public_source_pending``: a public source exists (EPA discharge monitoring
  reports) but its data is not loaded yet.
- ``no_public_data``: no public per-plant source exists; the KPI is defined
  with its formula, frequency and goal, and has no figure.
"""
from dataclasses import dataclass
from typing import Optional

PUBLIC = "public_data"
PENDING = "public_source_pending"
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

    def unit_en(self) -> str:
        return "per million hours" if self.unit == "por millón de horas" else self.unit


GOAL_TBD_ES = "Meta por definir"
GOAL_TBD_EN = "Goal to be defined"

KPIS = (
    Kpi("K01", "Ingresos y costos", "Ingresos vs. presupuesto", "Revenue vs. budget",
        "Ingresos reales / ingresos presupuestados x 100",
        "Actual revenue / budgeted revenue x 100",
        "Mensual y acumulado", "Monthly and year to date",
        GOAL_TBD_ES, GOAL_TBD_EN, 100.0, "%", None, NONE),
    Kpi("K02", "Ingresos y costos", "Costos vs. presupuesto", "Costs vs. budget",
        "Costos reales / costos presupuestados x 100",
        "Actual costs / budgeted costs x 100",
        "Mensual y acumulado", "Monthly and year to date",
        GOAL_TBD_ES, GOAL_TBD_EN, 100.0, "%", None, NONE),
    Kpi("K03", "Ingresos y costos", "Margen EBITDA vs. P&L del contrato",
        "EBITDA margin vs. contract P&L",
        "EBITDA / ingresos x 100",
        "EBITDA / revenue x 100",
        "Mensual y acumulado", "Monthly and year to date",
        "Margen del P&L replanteado del contrato",
        "Margin of the contract's restated P&L",
        100.0, "%", None, NONE),
    Kpi("K04", "Mantenimiento", "Cumplimiento del plan preventivo",
        "Preventive maintenance plan compliance",
        "Mantenciones preventivas ejecutadas / programadas x 100",
        "Preventive maintenance tasks done / scheduled x 100",
        "Mensual", "Monthly", GOAL_TBD_ES, GOAL_TBD_EN, 100.0, "%", None, NONE),
    Kpi("K05", "Mantenimiento", "Disponibilidad de equipos críticos",
        "Critical equipment availability",
        "Horas disponibles / horas del período x 100",
        "Available hours / hours in the period x 100",
        "Mensual", "Monthly", GOAL_TBD_ES, GOAL_TBD_EN, 100.0, "%", None, NONE),
    Kpi("K06", "Mantenimiento", "Cierre de órdenes de trabajo", "Work order closure",
        "OT cerradas / OT creadas x 100",
        "Work orders closed / work orders created x 100",
        "Mensual", "Monthly", GOAL_TBD_ES, GOAL_TBD_EN, 100.0, "%", None, NONE),
    Kpi("K07", "Sistema de gestión integrado", "Cumplimiento del Plan de Normalización",
        "Management system normalisation plan compliance",
        "Promedio del cumplimiento de los tres componentes del plan, en %",
        "Average completion of the plan's three components, in %",
        "Mensual", "Monthly", "Sobre 90 %", "Above 90 %", 1.0, "%", 90.0, NONE),
    Kpi("K08", "Sistema de gestión integrado", "Muestras dentro de norma",
        "Samples within limits",
        "Muestras dentro del límite / muestras analizadas x 100",
        "Samples within the limit / samples analysed x 100",
        "Mensual", "Monthly", GOAL_TBD_ES, GOAL_TBD_EN, 100.0, "%", None, PENDING),
    Kpi("K09", "Sistema de gestión integrado", "Cierre de hallazgos", "Findings closure",
        "Hallazgos cerrados / hallazgos abiertos x 100; aparte, acciones abiertas por "
        "más de 60 días",
        "Findings closed / findings opened x 100; separately, actions open for more "
        "than 60 days",
        "Mensual", "Monthly",
        "Umbral de 60 días para acciones abiertas; meta de % por definir",
        "60-day threshold for open actions; % goal to be defined",
        100.0, "%", None, NONE),
    Kpi("K10", "Seguridad", "Índice de frecuencia", "Frequency rate",
        "Casos con días perdidos x 1.000.000 / horas trabajadas",
        "Cases with days away x 1,000,000 / hours worked",
        "Mensual en 2019; anual con datos de OSHA", "Monthly in 2019; annual with OSHA data",
        GOAL_TBD_ES, GOAL_TBD_EN, 1_000_000.0, "por millón de horas", None, PUBLIC),
    Kpi("K11", "Seguridad", "Índice de gravedad", "Severity rate",
        "Días perdidos x 1.000.000 / horas trabajadas",
        "Days away x 1,000,000 / hours worked",
        "Mensual en 2019; anual con datos de OSHA", "Monthly in 2019; annual with OSHA data",
        GOAL_TBD_ES, GOAL_TBD_EN, 1_000_000.0, "por millón de horas", None, PUBLIC),
)

BY_CODE = {k.code: k for k in KPIS}
