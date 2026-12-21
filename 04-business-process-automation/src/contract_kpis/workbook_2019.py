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
from xlsxwriter.format import Format
from xlsxwriter.workbook import Workbook
from xlsxwriter.worksheet import Worksheet

from . import vba_build
from .catalogue import KPIS, PENDING, PUBLIC
from . import sources
from .sources import CONTRACTS, Plant, Sector

PERIOD = "2019"
MASTER = "Maestra"
DASHBOARD = "Dashboard"
FIRST_KPI_ROW = 8          # 1-based row of K01 on a contract sheet
MASTER_FIRST_ROW = 4       # 1-based row of the first master record
STATUS_CELL = "A3"         # dashboard cell where KpiCarga writes the last load
VBA_DIR = Path(__file__).resolve().parents[2] / "contract-kpi-scorecard" / "version-2019-excel-dashboard" / "vba"
SECTOR_FILE = Path(__file__).resolve().parents[2] / "contract-kpi-scorecard" / "data" / "osha_300a_2019_sector.csv"
MODULES = ("KpiNav", "KpiCarga")
BUTTONS = {  # sheet -> (cell, caption, macro)
    DASHBOARD: [("L3", "Cargar datos", "CargarDatos"), ("L5", "Hoja maestra", "IrMaestra")],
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
        self.num = wb.add_format({"bottom": 1, "bottom_color": "#BFBFBF", "num_format": "0.0",
                                  "align": "center"})
        self.factor = wb.add_format({"bottom": 1, "bottom_color": "#BFBFBF", "num_format": "#,##0"})
        self.center = wb.add_format({"bottom": 1, "bottom_color": "#BFBFBF", "align": "center"})
        self.total = wb.add_format({"bold": True, "num_format": "0.0", "align": "center"})
        self.wrap = wb.add_format({"text_wrap": True, "valign": "top"})
        self.link = wb.add_format({"font_color": "#1757AC", "underline": 1})
        self.link_center = wb.add_format({"font_color": "#1757AC", "underline": 1, "align": "center",
                                          "bottom": 1, "bottom_color": "#BFBFBF"})
        self.note = wb.add_format({"italic": True, "font_color": "#666666"})
        self.big = wb.add_format({"bold": True, "font_size": 22})
        self.huge = wb.add_format({"bold": True, "font_size": 28})
        blue = {"bold": True, "font_color": "#FFFFFF", "bg_color": "#1B64BE", "valign": "vcenter"}
        self.head_big = wb.add_format({**blue, "font_size": 14})
        self.head_big_center = wb.add_format({**blue, "font_size": 12, "align": "center"})
        self.head_center = wb.add_format({**blue, "align": "center"})
        self.head_vertical = wb.add_format({**blue, "align": "center", "rotation": 90})
        self.goal = wb.add_format({"italic": True, "font_color": "#404040", "align": "center",
                                   "bottom": 1, "bottom_color": "#BFBFBF", "font_size": 9})
        self.cell = wb.add_format({"num_format": "0.0", "align": "center", "border": 1,
                                   "border_color": "#D9D9D9", "font_color": "#595959"})
        self.pct = wb.add_format({"bottom": 1, "bottom_color": "#BFBFBF", "num_format": "0%",
                                  "align": "center"})
        self.pct_big = wb.add_format({"bold": True, "font_size": 14, "num_format": "0%"})
        self.link_bold = wb.add_format({"font_color": "#1757AC", "underline": 1, "bold": True,
                                        "align": "center"})
        self.good = wb.add_format(GOOD)
        self.bad = wb.add_format(BAD)

    def header(self, ws: Worksheet, row: int, labels: Sequence[str], fmt: Optional[Format] = None) -> None:
        for col, text in enumerate(labels):
            ws.write(row - 1, col, text, fmt or self.head)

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


OP_TEXT = {">": ">", ">=": "≥", "<": "<", "<=": "≤"}
STATUS_FIRST, STATUS_LAST = f"H{FIRST_KPI_ROW}", f"H{FIRST_KPI_ROW + len(KPIS) - 1}"
SUMMARY_TITLE_ROW = 16     # 1-based rows of the dashboard's summary matrix
SUMMARY_HEAD_ROW = 18
SUMMARY_FIRST_ROW = 20
GOOD = {"bg_color": "#C6EFCE", "font_color": "#006100"}
BAD = {"bg_color": "#FFC7CE", "font_color": "#9C0006"}


def _state(code: str, value: Optional[float]) -> str:
    k = next(x for x in KPIS if x.code == code)
    if value is None:
        return "Sin dato"
    if k.threshold is None:
        return "Sin meta"
    return "Cumple" if k.meets(value) else "No cumple"


def goal_label(code: str) -> str:
    """Short goal for the dashboard: 'Hasta 8,6' or 'Sobre 90 %'."""
    k = next(x for x in KPIS if x.code == code)
    if k.threshold is None:
        return "P&L"
    number = f"{k.threshold:,.1f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{OP_TEXT[k.op]} {number}{' %' if k.unit == '%' else ''}"


def compliance(letter: str, figures: Figures) -> Tuple[int, int]:
    """KPIs that meet their goal, and KPIs with a figure and a goal."""
    states = [_state(k.code, _value(letter, k.code, figures)) for k in KPIS]
    return states.count("Cumple"), states.count("Cumple") + states.count("No cumple")


def _value(letter: str, code: str, figures: Figures) -> Optional[float]:
    factor = next(k.factor for k in KPIS if k.code == code)
    return _rate(*figures[letter][code], factor) if code in figures[letter] else None


def _contract(b: _Book, ws: Worksheet, letter: str, last: int, figures: Figures) -> None:
    r = _ranges(last)
    ws.write("A1", f"{sheet_name(letter)} · evaluación {PERIOD}", b.big)
    ws.set_row(0, 29)
    b.link_to(ws, "H1", "Volver al dashboard", DASHBOARD)
    for row, label, text in ((3, "Contrato", letter), (4, "Administrador/a de contrato", admin_label(letter)),
                             (5, "Período", PERIOD)):
        ws.write(row - 1, 0, label, b.bold)
        ws.write_string(row - 1, 1, text)
    met, rated = compliance(letter, figures)
    span = f"{STATUS_FIRST}:{STATUS_LAST}"
    yes, no = f'COUNTIF({span},"Cumple")', f'COUNTIF({span},"No cumple")'
    ws.write("C4", "Estado de cumplimiento", b.bold)
    ws.write_formula("D4", f'=IF({yes}+{no}=0,"Sin dato",{yes}/({yes}+{no}))', b.pct_big,
                     met / rated if rated else "Sin dato")
    ws.write_formula("E4", f'={yes}&" de "&({yes}+{no})&" KPIs con dato y meta cumplen la meta"',
                     b.note, f"{met} de {rated} KPIs con dato y meta cumplen la meta")
    b.header(ws, FIRST_KPI_ROW - 1, ["Código", "KPI", "Eje", "Frecuencia", "Meta", "Factor",
                                     "Valor", "Estado", "Umbral"], b.head_big)
    ws.set_row(FIRST_KPI_ROW - 2, 20)
    for i, k in enumerate(KPIS):
        row = FIRST_KPI_ROW + i
        x = row - 1
        for col, text in enumerate((k.code, k.name_es, k.axis_es, k.frequency_es, k.goal_es)):
            ws.write_string(x, col, text, b.row)
        ws.write_number(x, 5, k.factor, b.factor)
        if k.threshold is not None:
            ws.write_number(x, 8, k.threshold, b.row)
        value = _value(letter, k.code, figures)
        match = f'{r["A"]},$B$3,{r["B"]},$A{row}'
        ws.write_formula(x, 6, (f'=IF(COUNTIFS({match},{r["D"]},"<>")=0,"Sin dato",'
                                f'ROUND(SUMIFS({r["D"]},{match})*$F{row}/SUMIFS({r["E"]},{match}),1))'),
                         b.num, "Sin dato" if value is None else value)
        ws.write_formula(x, 7, (f'=IF(NOT(ISNUMBER(G{row})),"Sin dato",IF(I{row}="","Sin meta",'
                                f'IF(G{row}{k.op}I{row},"Cumple","No cumple")))'),
                         b.center, _state(k.code, value))
    cells = f"G{FIRST_KPI_ROW}:{STATUS_LAST}"
    for word, fmt in (("Cumple", b.good), ("No cumple", b.bad)):
        ws.conditional_format(cells, {"type": "formula", "criteria": f'=$H{FIRST_KPI_ROW}="{word}"',
                                      "format": fmt})
    for col, width in enumerate([24.3, 38, 26, 34, 50, 10, 10, 12, 8, 3]):
        ws.set_column(col, col, width, None, {"hidden": col == 8})
    _buttons(ws, "contract")


def value_cell(letter: str, code: str) -> str:
    row = FIRST_KPI_ROW + [k.code for k in KPIS].index(code)
    return f"'{sheet_name(letter)}'!$G${row}"


def _portfolio(r: Dict[str, str], code: str) -> str:
    factor = next(k.factor for k in KPIS if k.code == code)
    return f'=ROUND(SUMIFS({r["D"]},{r["B"]},"{code}")*{factor:.0f}/SUMIFS({r["E"]},{r["B"]},"{code}"),1)'


def _dashboard(b: _Book, ws: Worksheet, last: int, figures: Figures) -> None:
    r = _ranges(last)
    letters = list(CONTRACTS)
    ws.write("A1", "KPI's AdM - O&M", b.huge)
    ws.set_row(0, 37)
    ws.write("A2", f"Evaluación de administradores de contrato, {PERIOD}. Seguridad con datos públicos "
                   "de OSHA y meta del sector; los demás KPIs tienen fórmula y meta, sin cifras "
                   "públicas por planta.")
    ws.write(STATUS_CELL, "Datos iniciales: OSHA Form 300A 2019. Cargar datos actualiza la hoja maestra.", b.note)
    ws.write("A5", "Cartera: suma de numeradores sobre suma de denominadores, no promedio de los índices.")
    ws.write("A6", f"KPIs {KPIS[0].code} a {KPIS[-1].code}, metas y sus fuentes: hoja KPIs.")
    labels = ["Contrato", "Administrador/a", "Estado de cumplimiento", "Índice de frecuencia",
              "Índice de gravedad", "KPIs con dato (de 11)", "Hoja"]
    for i, label in enumerate(labels):
        ws.write(7 + i, 1, label, b.head)
    factor = {k.code: k.factor for k in KPIS}
    for j, letter in enumerate(letters):
        c = 2 + j
        ws.write_string(7, c, letter, b.head_center)
        ws.write_string(8, c, admin_label(letter), b.center)
        met, rated = compliance(letter, figures)
        ws.write_formula(9, c, f"='{sheet_name(letter)}'!$D$4", b.pct, met / rated if rated else "Sin dato")
        for x, code in ((10, "K10"), (11, "K11")):
            ws.write_formula(x, c, f"={value_cell(letter, code)}", b.num,
                             _rate(*figures[letter][code], factor[code]))
        span = f"'{sheet_name(letter)}'!$G${FIRST_KPI_ROW}:$G${FIRST_KPI_ROW + len(KPIS) - 1}"
        ws.write_formula(12, c, f"=COUNT({span})", b.center, len(figures[letter]))
        ws.write_url(13, c, f"internal:'{sheet_name(letter)}'!A1", b.link_center, string=f"Ver {sheet_name(letter)}")
    cart = 2 + len(letters)
    ws.write_string(7, cart, "Cartera", b.head_center)
    for x, code in ((10, "K10"), (11, "K11")):
        num = sum(f[code][0] for f in figures.values())
        den = sum(f[code][1] for f in figures.values())
        ws.write_formula(x, cart, _portfolio(r, code), b.total, _rate(num, den, factor[code]))
    for x in range(8, 14):
        if x not in (10, 11):
            ws.write_blank(x, cart, None, b.center)
    for x in range(7, 14):
        ws.set_row(x, 16)
    good_bad = (("Cumple", b.good), ("No cumple", b.bad))
    for j, letter in enumerate(letters):
        for x, code in ((10, "K10"), (11, "K11")):
            status = f"'{sheet_name(letter)}'!$H${FIRST_KPI_ROW + [k.code for k in KPIS].index(code)}"
            for word, fmt in good_bad:
                ws.conditional_format(x, 2 + j, x, 2 + j, {"type": "formula", "criteria": f'={status}="{word}"',
                                                           "format": fmt})
    # Summary matrix: one row per contract, one column per KPI, coloured by the contract sheet's status.
    t = SUMMARY_TITLE_ROW - 1
    ws.merge_range(t, 1, t, 4, "RESUMEN GENERAL", b.title)
    ws.set_row(t, 40)
    h = SUMMARY_HEAD_ROW - 1
    ws.write(h, 1, "Código KPI", b.head_big)
    ws.write(h + 1, 1, "Meta", b.head)
    ws.set_row(h, 20)
    for i, k in enumerate(KPIS):
        ws.write_string(h, 2 + i, k.code, b.head_big_center)
        ws.write_string(h + 1, 2 + i, goal_label(k.code), b.goal)
    first = SUMMARY_FIRST_ROW - 1
    ws.merge_range(first, 0, first + len(letters) - 1, 0, "Contrato", b.head_vertical)
    for j, letter in enumerate(letters):
        x = first + j
        ws.set_row(x, 16)
        ws.write_url(x, 1, f"internal:'{sheet_name(letter)}'!A1", b.link_bold, string=letter)
        for i, k in enumerate(KPIS):
            value = _value(letter, k.code, figures)
            ws.write_formula(x, 2 + i, f"={value_cell(letter, k.code)}", b.cell,
                             "Sin dato" if value is None else value)
            status = f"'{sheet_name(letter)}'!$H${FIRST_KPI_ROW + i}"
            for word, fmt in good_bad:
                ws.conditional_format(x, 2 + i, x, 2 + i, {"type": "formula",
                                                           "criteria": f'={status}="{word}"', "format": fmt})
    x = first + len(letters)
    ws.write(x, 1, "Cartera", b.bold)
    for code in ("K10", "K11"):
        i = [k.code for k in KPIS].index(code)
        num = sum(f[code][0] for f in figures.values())
        den = sum(f[code][1] for f in figures.values())
        ws.write_formula(x, 2 + i, _portfolio(r, code), b.total, _rate(num, den, factor[code]))
    ws.write(x + 2, 1, "Verde: cumple la meta. Rojo: no la cumple. Sin dato: no hay cifra pública por "
                       "planta; la hoja maestra la recibe con Cargar datos. Los valores en % son K01 a K09.",
             b.note)
    for col, width in enumerate([3, 22, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 3]):
        ws.set_column(col, col, width)
    _buttons(ws, DASHBOARD)
    ws.activate()


def _catalogue(b: _Book, ws: Worksheet) -> None:
    ws.write("A1", "Los 11 KPIs", b.title)
    b.header(ws, 3, ["Código", "Eje", "KPI", "Fórmula", "Frecuencia", "Meta", "Fuente de la meta", "Datos"])
    labels = {PUBLIC: "Datos públicos (OSHA)", PENDING: "Fuente pública, datos pendientes"}
    for i, k in enumerate(KPIS):
        values = [k.code, k.axis_es, k.name_es, k.formula_es, k.frequency_es, k.goal_es, k.source_es,
                  labels.get(k.data_status, "Sin dato público por planta")]
        for col, value in enumerate(values):
            ws.write_string(3 + i, col, value, b.wrap)
    for col, width in enumerate([9, 24, 34, 48, 22, 30, 48, 28]):
        ws.set_column(col, col, width)


def _sources(b: _Book, ws: Worksheet, plants: Sequence[Plant], sector: Sector) -> None:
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
    x = 4 + len(plants)
    ws.write_string(x, 0, "Sector", b.bold)
    ws.write_string(x, 2, f"{sector.establishments} establecimientos NAICS 221320 con "
                          f"{sources.MIN_HOURS:,} horas o más".replace(",", "."), b.bold)
    for col, number in enumerate([sector.hours, sector.dafw_cases, sector.dafw_days], 5):
        ws.write_number(x, col, number, b.bold)
    ws.write(x + 2, 0, "La fila Sector da la meta de K10 y K11: el índice del sector en el mismo año "
                       "y archivo. Fuentes de las demás metas: hoja KPIs.", b.note)
    for col, width in enumerate([10, 20, 40, 16, 8, 16, 22, 14]):
        ws.set_column(col, col, width)


def build(plants: Sequence[Plant], path: Path, sector: Optional[Sector] = None,
          vba_dir: Path = VBA_DIR) -> Path:
    """Write the macro workbook (.xlsm). The same inputs always give the same bytes."""
    path = Path(path)
    sector = sector or sources.read_sector(SECTOR_FILE)
    figures = _figures(plants)
    with tempfile.TemporaryDirectory() as tmp:
        bin_path = Path(tmp) / "vbaProject.bin"
        bin_path.write_bytes(vba_build.build(modules(vba_dir)))
        wb = xlsxwriter.Workbook(str(path))
        wb.set_properties({"title": "Evaluación de administradores de contrato 2019 (reconstrucción)",
                           "created": datetime.datetime(2026, 12, 21)})
        wb.set_vba_name("ThisWorkbook")
        wb.add_vba_project(str(bin_path))
        b = _Book(wb)
        sheets = {}
        for name in SHEETS:
            sheets[name] = wb.add_worksheet(name)
            sheets[name].set_vba_name(code_name(name))
            sheets[name].set_landscape()
            sheets[name].fit_to_pages(1, 0)
        last = _master(b, sheets[MASTER], plants, figures)
        for letter in CONTRACTS:
            _contract(b, sheets[sheet_name(letter)], letter, last, figures)
        _dashboard(b, sheets[DASHBOARD], last, figures)
        _catalogue(b, sheets["KPIs"])
        _sources(b, sheets["Fuentes"], plants, sector)
        wb.close()
    return path
