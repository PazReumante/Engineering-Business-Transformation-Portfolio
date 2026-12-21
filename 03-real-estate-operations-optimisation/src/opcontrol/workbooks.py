"""Build the two 2026 control workbooks with live formulas.

``operational_workbook`` rebuilds the operational control: one row per case,
the state from a validation list, parameter cells instead of TODAY(), and
formulas for days, alert, suggested action, priority and bridge key, plus a
panel with filters. ``financial_workbook`` rebuilds the financial control:
one row per obligation, total = base + expenses, balance and financial status
by formula, and a consolidation by month and category.

Formulas are written as text; Excel or LibreOffice computes them on opening.
The consolidation uses COUNTIFS and SUMIFS: the 2026 file used pivot tables,
which openpyxl cannot create.
"""
from __future__ import annotations

import datetime as dt
from typing import List, Sequence

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.worksheet import Worksheet

from . import rules_2026 as r

ALL = "(Todos)"
HEADER_FILL = PatternFill("solid", fgColor="1F3A5F")
HEADER_FONT = Font(bold=True, color="FFFFFF")
PARAM_FILL = PatternFill("solid", fgColor="FFF4CC")
RED = PatternFill("solid", fgColor="F8D7DA")
AMBER = PatternFill("solid", fgColor="FFE8B3")
GREEN = PatternFill("solid", fgColor="D9F2E1")
GREY = PatternFill("solid", fgColor="E9ECEF")
DATE = "yyyy-mm-dd"
MONEY = "#,##0.00"

OPS_SHEET = "Control operativo"
OPS_HEADERS = (
    "Código", "Categoría", "Mes de alta", "Fecha de alta", "Fecha de notificación",
    "Estado", "Días desde alta", "Días desde notificación", "Alerta",
    "Acción sugerida", "Prioridad", "Clave puente",
)
OPS_FIRST = 8  # first data row

FIN_SHEET = "Registro"
FIN_HEADERS = (
    "Código", "Categoría", "Mes de emisión", "Fecha de emisión", "Importe base",
    "Gastos", "Total", "Pagado a la fecha", "Saldo", "Estado financiero",
    "Estado operativo", "Clave puente",
)
FIN_FIRST = 6


def _header(ws: Worksheet, row: int, headers: Sequence[str], widths: Sequence[int] = ()) -> None:
    for i, h in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=i, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def _page(ws: Worksheet, area: str) -> None:
    """Print area on one landscape page: used for the PNG views."""
    ws.print_area = area
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _param(ws: Worksheet, row: int, label: str, value: object, fmt: str = "General") -> None:
    """Label in A:C (merged), value in D, so long labels stay readable."""
    ws.cell(row=row, column=1, value=label).font = Font(bold=True)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
    c = ws.cell(row=row, column=4, value=value)
    c.fill = PARAM_FILL
    c.number_format = fmt


def _lists(wb: Workbook, columns: Sequence[Sequence[str]], titles: Sequence[str]) -> Worksheet:
    ws = wb.create_sheet("Listas")
    for j, (title, values) in enumerate(zip(titles, columns), start=1):
        ws.cell(row=1, column=j, value=title).font = Font(bold=True)
        for i, v in enumerate(values, start=2):
            ws.cell(row=i, column=j, value=v)
        ws.column_dimensions[get_column_letter(j)].width = 22
    return ws


def _list_validation(ws: Worksheet, source: str, target: str) -> None:
    dv = DataValidation(type="list", formula1=source, allow_blank=True)
    dv.error = "Elija un valor de la lista."
    dv.errorTitle = "Valor no válido"
    ws.add_data_validation(dv)
    dv.add(target)


def _quality_formatting(ws: Worksheet, first: int, last: int, key_col: str, required: Sequence[str]) -> None:
    """Duplicated keys and blank required fields, as in 2026."""
    key_rng = f"${key_col}${first}:${key_col}${last}"
    ws.conditional_formatting.add(
        f"{key_col}{first}:{key_col}{last}",
        FormulaRule(formula=[f"COUNTIF({key_rng},{key_col}{first})>1"], fill=RED),
    )
    for col in required:
        ws.conditional_formatting.add(
            f"{col}{first}:{col}{last}", FormulaRule(formula=[f"ISBLANK({col}{first})"], fill=AMBER)
        )


def operational_workbook(rows: Sequence[r.OperationalRow], p: r.Parameters) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = OPS_SHEET
    ws["A1"] = "Control operativo"
    ws["A1"].font = Font(bold=True, size=14)
    _param(ws, 2, "Fecha de corte", p.cut, DATE)
    _param(ws, 3, "Plazo de notificación (días)", p.notify_deadline_days)
    _param(ws, 4, "Plazo de pago (días)", p.payment_deadline_days)
    _param(ws, 5, "Margen de aviso (días)", p.warning_margin_days)
    _header(ws, OPS_FIRST - 1, OPS_HEADERS, (12, 11, 11, 13, 14, 14, 10, 13, 13, 32, 10, 14))
    ws.freeze_panes = f"A{OPS_FIRST}"
    last = OPS_FIRST + len(rows) - 1
    for i, row in enumerate(rows):
        n = OPS_FIRST + i
        ws.cell(n, 1, row.case_id)
        ws.cell(n, 2, row.category)
        ws.cell(n, 3, row.month)
        ws.cell(n, 4, row.created).number_format = DATE
        ws.cell(n, 5, row.notified).number_format = DATE
        ws.cell(n, 6, row.state)
        ws.cell(n, 7, f'=IF(D{n}="","",$D$2-D{n})')
        ws.cell(n, 8, f'=IF(E{n}="","",$D$2-E{n})')
        ws.cell(n, 9, (
            f'=IF(F{n}="","",IF(OR(F{n}="{r.APPEAL}",F{n}="{r.COLLECTION}"),"{r.BLOCKED}",'
            f'IF(OR(F{n}="{r.PAID}",F{n}="{r.DISMISSED}"),"{r.OK}",'
            f'IF(IF(H{n}="",$D$3-G{n},$D$4-H{n})<=$D$5,"{r.URGENT}","{r.FOLLOW_UP}"))))'
        ))
        ws.cell(n, 10, (
            f'=IF(I{n}="","",IF(I{n}="{r.URGENT}","{r.ACTIONS[r.URGENT]}",'
            f'IF(I{n}="{r.BLOCKED}","{r.ACTIONS[r.BLOCKED]}",'
            f'IF(I{n}="{r.FOLLOW_UP}","{r.ACTIONS[r.FOLLOW_UP]}","{r.ACTIONS[r.OK]}"))))'
        ))
        ws.cell(n, 11, (
            f'=IF(I{n}="","",IF(OR(I{n}="{r.URGENT}",I{n}="{r.BLOCKED}"),1,'
            f'IF(I{n}="{r.FOLLOW_UP}",2,IF(I{n}="{r.OK}",4,3))))'
        ))
        ws.cell(n, 12, f'=A{n}&"|"&B{n}')
    table = Table(displayName="TablaOperativa", ref=f"A{OPS_FIRST - 1}:L{last}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(table)
    _quality_formatting(ws, OPS_FIRST, last, "A", ("A", "B", "D", "F"))
    for value, fill in ((r.URGENT, RED), (r.BLOCKED, AMBER), (r.OK, GREEN), (r.FOLLOW_UP, GREY)):
        ws.conditional_formatting.add(
            f"I{OPS_FIRST}:I{last}", FormulaRule(formula=[f'I{OPS_FIRST}="{value}"'], fill=fill)
        )
    months = sorted({row.month for row in rows})
    categories = sorted({row.category for row in rows})
    lists = _lists(wb, (r.STATES, r.ALERTS, [ALL, *months], [ALL, *categories], [ALL, *r.STATES]),
                   ("Estados", "Alertas", "Meses", "Categorías", "Filtro de estado"))
    _list_validation(ws, f"=Listas!$A$2:$A${1 + len(r.STATES)}", f"F{OPS_FIRST}:F{last}")
    _panel(wb, last, len(months), len(categories))
    wb.move_sheet(lists, offset=1)
    _page(ws, f"A1:L{OPS_FIRST + 24}")
    return wb


def _panel(wb: Workbook, last: int, n_months: int, n_categories: int) -> None:
    ws = wb.create_sheet("Panel")
    ws["A1"] = "Panel de control operativo"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Fecha de corte"
    ws["B2"] = f"='{OPS_SHEET}'!D2"
    ws["B2"].number_format = DATE
    for row, label in ((3, "Mes de alta"), (4, "Categoría"), (5, "Estado")):
        ws.cell(row, 1, label).font = Font(bold=True)
        ws.cell(row, 2, ALL).fill = PARAM_FILL
    _list_validation(ws, f"=Listas!$C$2:$C${2 + n_months}", "B3")
    _list_validation(ws, f"=Listas!$D$2:$D${2 + n_categories}", "B4")
    _list_validation(ws, f"=Listas!$E$2:$E${2 + len(r.STATES)}", "B5")

    def rng(col: str) -> str:
        return f"'{OPS_SHEET}'!${col}${OPS_FIRST}:${col}${last}"

    month_cat = (
        f'{rng("C")},IF($B$3="{ALL}","*",$B$3),'
        f'{rng("B")},IF($B$4="{ALL}","*",$B$4)'
    )
    filters = f'{month_cat},{rng("F")},IF($B$5="{ALL}","*",$B$5)'
    _header(ws, 7, ("Alerta", "Casos", "% del filtro", "Acción sugerida", "", ""),
            (34, 13, 13, 13, 13, 13))
    ws.merge_cells("D7:F7")
    for i, a in enumerate(r.ALERTS):
        n = 8 + i
        ws.cell(n, 1, a)
        ws.cell(n, 2, f"=COUNTIFS({rng('I')},A{n},{filters})")
        ws.cell(n, 3, f"=IF($B$12=0,0,B{n}/$B$12)").number_format = "0.0%"
        ws.cell(n, 4, r.ACTIONS[a])
        ws.merge_cells(start_row=n, start_column=4, end_row=n, end_column=6)
    ws["A12"] = "Total del filtro"
    ws["A12"].font = Font(bold=True)
    ws["B12"] = "=SUM(B8:B11)"
    ws["A13"] = "Prioridad 1 (urgente o bloqueado)"
    ws["B13"] = f"=COUNTIFS({rng('K')},1,{filters})"

    _header(ws, 15, ("Estado", *r.ALERTS, "Total"))
    for i, s in enumerate(r.STATES):
        n = 16 + i
        ws.cell(n, 1, s)
        for j in range(2, 2 + len(r.ALERTS)):
            col = get_column_letter(j)
            ws.cell(n, j, f'=COUNTIFS({rng("F")},$A{n},{rng("I")},{col}$15,{month_cat})')
        ws.cell(n, 6, f"=SUM(B{n}:E{n})")
    _page(ws, f"A1:F{15 + len(r.STATES)}")


def financial_workbook(rows: Sequence[r.FinancialRow], cut: dt.date) -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = FIN_SHEET
    ws["A1"] = "Control financiero"
    ws["A1"].font = Font(bold=True, size=14)
    _param(ws, 2, "Fecha de corte", cut, DATE)
    ws["A3"] = "Importes en euros. Total = importe base + gastos."
    _header(ws, FIN_FIRST - 1, FIN_HEADERS, (12, 11, 11, 13, 12, 10, 12, 14, 12, 14, 15, 14))
    ws.freeze_panes = f"A{FIN_FIRST}"
    last = FIN_FIRST + len(rows) - 1
    for i, row in enumerate(rows):
        n = FIN_FIRST + i
        ws.cell(n, 1, row.case_id)
        ws.cell(n, 2, row.category)
        ws.cell(n, 3, row.month)
        ws.cell(n, 4, row.issued).number_format = DATE
        ws.cell(n, 5, row.base / 100).number_format = MONEY
        ws.cell(n, 6, row.expense / 100).number_format = MONEY
        ws.cell(n, 7, f"=ROUND(E{n}+F{n},2)").number_format = MONEY
        ws.cell(n, 8, row.paid / 100).number_format = MONEY
        ws.cell(n, 9, f"=ROUND(G{n}-H{n},2)").number_format = MONEY
        ws.cell(n, 10, (
            f'=IF(H{n}=0,"{r.PENDING}",IF(I{n}>0,"{r.FIN_PARTIAL}",'
            f'IF(I{n}=0,"{r.FIN_PAID}","{r.OVERPAID}")))'
        ))
        ws.cell(n, 11, row.operational_state)
        ws.cell(n, 12, f'=A{n}&"|"&B{n}')
    table = Table(displayName="TablaFinanciera", ref=f"A{FIN_FIRST - 1}:L{last}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True)
    ws.add_table(table)
    _quality_formatting(ws, FIN_FIRST, last, "A", ("A", "B", "D", "E"))
    ws.conditional_formatting.add(
        f"J{FIN_FIRST}:J{last}", FormulaRule(formula=[f'J{FIN_FIRST}="{r.OVERPAID}"'], fill=AMBER)
    )
    lists = _lists(wb, (r.FIN_STATUSES, r.STATES), ("Estados financieros", "Estados operativos"))
    _list_validation(ws, f"=Listas!$B$2:$B${1 + len(r.STATES)}", f"K{FIN_FIRST}:K{last}")
    _consolidation(wb, rows, last)
    wb.move_sheet(lists, offset=1)
    _page(ws, f"A1:L{FIN_FIRST + 24}")
    return wb


def _consolidation(wb: Workbook, rows: Sequence[r.FinancialRow], last: int) -> None:
    ws = wb.create_sheet("Consolidado")
    ws["A1"] = "Consolidado por mes de emisión y categoría"
    ws["A1"].font = Font(bold=True, size=14)

    def rng(col: str) -> str:
        return f"'{FIN_SHEET}'!${col}${FIN_FIRST}:${col}${last}"

    _header(ws, 3, ("Mes de emisión", "Categoría", "Obligaciones", "Total", "Pagado", "Saldo"),
            (16, 12, 14, 14, 14, 14))
    pairs: List[tuple] = sorted({(row.month, row.category) for row in rows})
    n = 4
    for month, cat in pairs:
        ws.cell(n, 1, month)
        ws.cell(n, 2, cat)
        crit = f'{rng("C")},$A{n},{rng("B")},$B{n}'
        ws.cell(n, 3, f"=COUNTIFS({crit})")
        for col, src in ((4, "G"), (5, "H"), (6, "I")):
            ws.cell(n, col, f"=ROUND(SUMIFS({rng(src)},{crit}),2)").number_format = MONEY
        n += 1
    ws.cell(n, 1, "Total").font = Font(bold=True)
    for col in range(3, 7):
        letter = get_column_letter(col)
        c = ws.cell(n, col, f"=ROUND(SUM({letter}4:{letter}{n - 1}),2)")
        c.number_format = MONEY if col > 3 else "General"
        c.font = Font(bold=True)
    total_row = n
    n += 2
    _header(ws, n, ("Estado financiero", "Obligaciones", "Saldo"), (16, 12, 14))
    for i, s in enumerate(r.FIN_STATUSES, start=1):
        ws.cell(n + i, 1, s)
        ws.cell(n + i, 2, f'=COUNTIFS({rng("J")},$A{n + i})')
        ws.cell(n + i, 3, f'=ROUND(SUMIFS({rng("I")},{rng("J")},$A{n + i}),2)').number_format = MONEY
    _page(ws, f"A1:F{max(total_row, n + len(r.FIN_STATUSES))}")
