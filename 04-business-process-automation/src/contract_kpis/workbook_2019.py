"""The 2019 workbook, recreated as a macro workbook: a dashboard, one sheet per contract, one master sheet.

The structure follows the author's description of the lost original: a dashboard that
leads to the seven contract sheets; each contract sheet shows the contract administrator
and the KPIs; every figure is read from the master sheet by formula. Its macros, in
``version-2019-excel-dashboard/vba/``, do what the original's did: move between the
dashboard and the contract sheets (``KpiNav``) and load the month's data into the master
sheet (``KpiCarga``). Labels are in Spanish, as in the original. Administrators are
anonymised. Every formula carries its computed value, and Excel recalculates on opening.
"""
import datetime
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import xlsxwriter
from xlsxwriter.workbook import Workbook
from xlsxwriter.worksheet import Worksheet

from . import vba_build
from .catalogue import KPIS, PENDING, PUBLIC
from .sources import CONTRACTS, Plant

PERIOD = "2019"
MASTER = "Maestra"
DASHBOARD = "Dashboard"
FIRST_KPI_ROW = 8          # 1-based row of K01 on a contract sheet
MASTER_FIRST_ROW = 4       # 1-based row of the first master record
STATUS_CELL = "A3"         # dashboard cell where KpiCarga writes the last load
VBA_DIR = Path(__file__).resolve().parents[2] / "contract-kpi-scorecard" / "version-2019-excel-dashboard" / "vba"
MODULES = ("KpiNav", "KpiCarga")
BUTTONS = {  # sheet -> (cell, caption, macro)
    DASHBOARD: [("H4", "Cargar datos", "CargarDatos"), ("H6", "Hoja maestra", "IrMaestra")],
    "contract": [("K3", "Dashboard", "IrDashboard"), ("K5", "Contrato anterior", "ContratoAnterior"),
                 ("K7", "Contrato siguiente", "ContratoSiguiente")],
    MASTER: [("H1", "Dashboard", "IrDashboard")],
}
SHEETS = [DASHBOARD] + [f"Contrato {x}" for x in CONTRACTS] + [MASTER, "KPIs", "Fuentes"]
Figures = Dict[str, Dict[str, Tuple[int, int]]]


def sheet_name(letter: str) -> str:
    return f"Contrato {letter}"


def admin_label(letter: str) -> str:
    return f"ADC {letter}"


def code_name(sheet: str) -> str:
    return f"Sheet{SHEETS.index(sheet) + 1}"


def modules(vba_dir: Path = VBA_DIR) -> List[dict]:
    """Document modules for the workbook and its sheets, then the .bas modules."""
    mods = [{"name": "ThisWorkbook", "document": True,
             "source": vba_build.document_source("ThisWorkbook", "workbook")}]
    mods += [{"name": code_name(s), "document": True,
              "source": vba_build.document_source(code_name(s), "sheet")} for s in SHEETS]
    for name in MODULES:
        mods.append({"name": name, "document": False,
                     "source": (vba_dir / f"{name}.bas").read_text(encoding="utf-8")})
    return mods


def _figures(plants: Sequence[Plant]) -> Figures:
    return {p.contract: {"K10": (p.dafw_cases, p.hours), "K11": (p.dafw_days, p.hours)} for p in plants}


def _rate(num: int, den: int, factor: float) -> float:
    return round(num * factor / den, 1)


class _Book:
    def __init__(self, wb: Workbook) -> None:
        self.wb = wb
        self.title = wb.add_format({"bold": True, "font_size": 14})
        self.bold = wb.add_format({"bold": True})
        self.head = wb.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#1B64BE",
                                   "valign": "vcenter", "text_wrap": True})
        self.row = wb.add_format({"bottom": 1, "bottom_color": "#BFBFBF"})
        self.num = wb.add_format({"bottom": 1, "bottom_color": "#BFBFBF", "num_format": "0.0"})
        self.total = wb.add_format({"bold": True, "num_format": "0.0"})
        self.wrap = wb.add_format({"text_wrap": True, "valign": "top"})
        self.link = wb.add_format({"font_color": "#1757AC", "underline": 1})
        self.note = wb.add_format({"italic": True, "font_color": "#666666"})

    def header(self, ws: Worksheet, row: int, labels: Sequence[str]) -> None:
        for col, text in enumerate(labels):
            ws.write(row - 1, col, text, self.head)

    def link_to(self, ws: Worksheet, cell: str, text: str, target: str) -> None:
        ws.write_url(cell, f"internal:'{target}'!A1", self.link, string=text)


def _buttons(ws: Worksheet, key: str) -> None:
    for cell, caption, macro in BUTTONS[key]:
        ws.insert_button(cell, {"macro": macro, "caption": caption, "width": 140, "height": 26})


def _master(b: _Book, ws: Worksheet, plants: Sequence[Plant], figures: Figures) -> int:
    ws.write("A1", "Hoja maestra: cada fila alimenta las hojas de contrato", b.title)
    ws.write("A2", "El botón Cargar datos del Dashboard escribe aquí los datos del mes.", b.note)
    b.header(ws, 3, ["Contrato", "Código KPI", "Período", "Numerador", "Denominador", "Fuente"])
    row = MASTER_FIRST_ROW
    for p in plants:
        for k in KPIS:
            r = row - 1
            ws.write_string(r, 0, p.contract)
            ws.write_string(r, 1, k.code)
            ws.write_string(r, 2, PERIOD)
            if k.data_status == PUBLIC:
                num, den = figures[p.contract][k.code]
                ws.write_number(r, 3, num)
                ws.write_number(r, 4, den)
                ws.write_string(r, 5, f"OSHA Form 300A 2019, establecimiento {p.establishment_id}")
            elif k.data_status == PENDING:
                ws.write_string(r, 5, "Fuente pública identificada, datos pendientes")
            else:
                ws.write_string(r, 5, "Sin dato público por planta")
            row += 1
    ws.freeze_panes(MASTER_FIRST_ROW - 1, 0)
    for col, width in enumerate([10, 12, 10, 12, 14, 52]):
        ws.set_column(col, col, width)
    _buttons(ws, MASTER)
    return row - 1


def _ranges(last: int) -> Dict[str, str]:
    return {c: f"{MASTER}!${c}${MASTER_FIRST_ROW}:${c}${last}" for c in "ABDE"}


def _state(value: Optional[float], threshold: Optional[float]) -> str:
    if value is None:
        return "Sin dato"
    if threshold is None:
        return "Sin meta"
    return "Cumple" if value > threshold else "No cumple"


def _contract(b: _Book, ws: Worksheet, letter: str, last: int, figures: Figures) -> None:
    r = _ranges(last)
    ws.write("A1", f"{sheet_name(letter)} · evaluación {PERIOD}", b.title)
    b.link_to(ws, "H1", "Volver al dashboard", DASHBOARD)
    for row, label, text in ((3, "Contrato", letter), (4, "Administrador/a de contrato", admin_label(letter)),
                             (5, "Período", PERIOD)):
        ws.write(row - 1, 0, label, b.bold)
        ws.write_string(row - 1, 1, text)
    b.header(ws, FIRST_KPI_ROW - 1, ["Código", "KPI", "Eje", "Frecuencia", "Meta", "Factor",
                                     "Valor", "Estado", "Umbral"])
    for i, k in enumerate(KPIS):
        row = FIRST_KPI_ROW + i
        x = row - 1
        for col, text in enumerate((k.code, k.name_es, k.axis_es, k.frequency_es, k.goal_es)):
            ws.write_string(x, col, text, b.row)
        ws.write_number(x, 5, k.factor, b.row)
        if k.threshold is not None:
            ws.write_number(x, 8, k.threshold, b.row)
        value = (_rate(*figures[letter][k.code], k.factor) if k.code in figures[letter] else None)
        match = f'{r["A"]},$B$3,{r["B"]},$A{row}'
        ws.write_formula(x, 6, (f'=IF(COUNTIFS({match},{r["D"]},"<>")=0,"Sin dato",'
                                f'ROUND(SUMIFS({r["D"]},{match})*$F{row}/SUMIFS({r["E"]},{match}),1))'),
                         b.num, "Sin dato" if value is None else value)
        ws.write_formula(x, 7, (f'=IF(NOT(ISNUMBER(G{row})),"Sin dato",IF(I{row}="","Sin meta",'
                                f'IF(G{row}>I{row},"Cumple","No cumple")))'),
                         b.row, _state(value, k.threshold))
    for col, width in enumerate([9, 42, 26, 24, 34, 11, 11, 12, 8, 3]):
        ws.set_column(col, col, width, None, {"hidden": col == 8})
    _buttons(ws, "contract")


def value_cell(letter: str, code: str) -> str:
    row = FIRST_KPI_ROW + [k.code for k in KPIS].index(code)
    return f"'{sheet_name(letter)}'!$G${row}"


def _dashboard(b: _Book, ws: Worksheet, last: int, figures: Figures) -> None:
    r = _ranges(last)
    ws.write("A1", f"Evaluación de administradores de contrato · {PERIOD}", b.title)
    ws.write("A2", "Seguridad con datos públicos de OSHA. Los demás KPIs tienen fórmula y meta, "
                   "sin cifras públicas por planta.")
    ws.write(STATUS_CELL, "Datos iniciales: OSHA Form 300A 2019. Cargar datos actualiza la hoja maestra.", b.note)
    b.header(ws, 4, ["Contrato", "Administrador/a", "Índice de frecuencia", "Índice de gravedad",
                     "KPIs con dato (de 11)", "Hoja"])
    factor = {k.code: k.factor for k in KPIS}
    for i, letter in enumerate(CONTRACTS):
        x = 4 + i
        ws.write_string(x, 0, letter, b.row)
        ws.write_string(x, 1, admin_label(letter), b.row)
        for col, code in ((2, "K10"), (3, "K11")):
            ws.write_formula(x, col, f"={value_cell(letter, code)}", b.num,
                             _rate(*figures[letter][code], factor[code]))
        span = f"'{sheet_name(letter)}'!$G${FIRST_KPI_ROW}:$G${FIRST_KPI_ROW + len(KPIS) - 1}"
        ws.write_formula(x, 4, f"=COUNT({span})", b.row, len(figures[letter]))
        b.link_to(ws, f"F{x + 1}", f"Ver {sheet_name(letter)}", sheet_name(letter))
    total = 4 + len(CONTRACTS)
    ws.write(total, 0, "Cartera", b.bold)
    for col, code in ((2, "K10"), (3, "K11")):
        num = sum(f[code][0] for f in figures.values())
        den = sum(f[code][1] for f in figures.values())
        ws.write_formula(total, col, (f'=ROUND(SUMIFS({r["D"]},{r["B"]},"{code}")*{factor[code]:.0f}'
                                      f'/SUMIFS({r["E"]},{r["B"]},"{code}"),1)'),
                         b.total, _rate(num, den, factor[code]))
    ws.write(total + 2, 0, "Cartera: suma de numeradores sobre suma de denominadores, no promedio de los índices.")
    ws.write(total + 3, 0, f"KPIs {KPIS[0].code} a {KPIS[-1].code}: hoja KPIs.")
    for col, width in enumerate([11, 17, 20, 20, 22, 18, 3]):
        ws.set_column(col, col, width)
    _buttons(ws, DASHBOARD)
    ws.activate()


def _catalogue(b: _Book, ws: Worksheet) -> None:
    ws.write("A1", "Los 11 KPIs", b.title)
    b.header(ws, 3, ["Código", "Eje", "KPI", "Fórmula", "Frecuencia", "Meta", "Datos"])
    labels = {PUBLIC: "Datos públicos (OSHA)", PENDING: "Fuente pública, datos pendientes"}
    for i, k in enumerate(KPIS):
        values = [k.code, k.axis_es, k.name_es, k.formula_es, k.frequency_es, k.goal_es,
                  labels.get(k.data_status, "Sin dato público por planta")]
        for col, value in enumerate(values):
            ws.write_string(3 + i, col, value, b.wrap)
    for col, width in enumerate([9, 24, 34, 48, 22, 30, 28]):
        ws.set_column(col, col, width)


def _sources(b: _Book, ws: Worksheet, plants: Sequence[Plant]) -> None:
    ws.write("A1", "Fuentes", b.title)
    ws.write("A2", "U.S. Department of Labor, OSHA. Injury Tracking Application, Form 300A summary data, "
                   "calendar year 2019. Datos del gobierno federal de EE. UU., sin derechos de autor en "
                   "EE. UU. (17 U.S.C. § 105).")
    b.header(ws, 4, ["Contrato", "Establecimiento OSHA", "Planta", "Ciudad", "Estado",
                     "Horas trabajadas", "Casos con días perdidos", "Días perdidos"])
    for i, p in enumerate(plants):
        for col, value in enumerate([p.contract, p.establishment_id, p.name, p.city, p.state]):
            ws.write_string(4 + i, col, value)
        for col, number in enumerate([p.hours, p.dafw_cases, p.dafw_days], 5):
            ws.write_number(4 + i, col, number)
    for col, width in enumerate([10, 20, 40, 16, 8, 16, 22, 14]):
        ws.set_column(col, col, width)


def build(plants: Sequence[Plant], path: Path, vba_dir: Path = VBA_DIR) -> Path:
    """Write the macro workbook (.xlsm). The same inputs always give the same bytes."""
    path = Path(path)
    figures = _figures(plants)
    with tempfile.TemporaryDirectory() as tmp:
        bin_path = Path(tmp) / "vbaProject.bin"
        bin_path.write_bytes(vba_build.build(modules(vba_dir)))
        wb = xlsxwriter.Workbook(str(path))
        wb.set_properties({"title": "Evaluación de administradores de contrato 2019 (reconstrucción)",
                           "created": datetime.datetime(2026, 12, 19)})
        wb.set_vba_name("ThisWorkbook")
        wb.add_vba_project(str(bin_path))
        b = _Book(wb)
        sheets = {}
        for name in SHEETS:
            sheets[name] = wb.add_worksheet(name)
            sheets[name].set_vba_name(code_name(name))
        last = _master(b, sheets[MASTER], plants, figures)
        for letter in CONTRACTS:
            _contract(b, sheets[sheet_name(letter)], letter, last, figures)
        _dashboard(b, sheets[DASHBOARD], last, figures)
        _catalogue(b, sheets["KPIs"])
        _sources(b, sheets["Fuentes"], plants)
        wb.close()
    return path
