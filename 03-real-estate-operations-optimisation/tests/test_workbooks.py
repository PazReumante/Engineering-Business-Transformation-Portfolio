"""The 2026 workbooks: structure, formulas, and the committed recalculated files."""
import datetime as dt
from pathlib import Path

import pytest
from openpyxl import load_workbook

from opcontrol import build, rules_2026 as r, workbooks as w

ROOT = Path(__file__).resolve().parents[1]
V2026 = ROOT / "version-2026-excel-control"
D = dt.date


@pytest.fixture(scope="module")
def rows(cases):
    co = r.cohort(cases, *build.COHORT)
    p = r.Parameters(cut=build.CUT)
    return co, p, r.operational_rows(co, p), r.financial_rows(co, p)


def test_operational_workbook_structure(rows):
    _, p, ops, _ = rows
    wb = w.operational_workbook(ops[:20], p)
    assert wb.sheetnames == ["Control operativo", "Panel", "Listas"]
    ws = wb["Control operativo"]
    assert [c.value for c in ws[w.OPS_FIRST - 1]] == list(w.OPS_HEADERS)
    assert ws["D2"].value == p.cut and ws["D5"].value == 10
    assert ws["G8"].value == '=IF(D8="","",$D$2-D8)'
    assert ws["I8"].value.startswith('=IF(F8="","",IF(OR(F8="En recurso",F8="En cobranza"),"Bloqueado"')
    assert "IF(H8=\"\",$D$3-G8,$D$4-H8)<=$D$5" in ws["I8"].value
    assert ws["L8"].value == '=A8&"|"&B8'
    assert list(ws.tables) == ["TablaOperativa"] and ws.tables["TablaOperativa"].ref == "A7:L27"
    assert ws.data_validations.dataValidation[0].formula1 == "=Listas!$A$2:$A$10"
    assert len(list(ws.conditional_formatting)) == 5
    panel = wb["Panel"]
    assert panel["B3"].value == w.ALL and len(panel.data_validations.dataValidation) == 3
    assert panel["B8"].value.startswith("=COUNTIFS('Control operativo'!$I$8:$I$27,A8,")


def test_financial_workbook_structure(rows):
    _, _, _, fin = rows
    wb = w.financial_workbook(fin[:10], build.CUT)
    assert wb.sheetnames == ["Registro", "Consolidado", "Listas"]
    ws = wb["Registro"]
    assert [c.value for c in ws[w.FIN_FIRST - 1]] == list(w.FIN_HEADERS)
    assert ws["G6"].value == "=ROUND(E6+F6,2)" and ws["I6"].value == "=ROUND(G6-H6,2)"
    assert ws["J6"].value == '=IF(H6=0,"Pendiente",IF(I6>0,"Parcial",IF(I6=0,"Pagada","Sobrepago")))'
    cons = wb["Consolidado"]
    assert cons["C4"].value.startswith("=COUNTIFS('Registro'!$C$6:$C$15,$A4,")


def _values(path, sheet, first, ncols):
    ws = load_workbook(path, data_only=True, read_only=True)[sheet]
    return [row for row in ws.iter_rows(min_row=first, max_col=ncols, values_only=True) if row[0] is not None]


def _date(v):
    return v.date() if isinstance(v, dt.datetime) else v


def test_committed_operational_workbook_matches_the_rules(rows):
    """Oracle: every formula LibreOffice computed equals the Python rule."""
    _, _, ops, _ = rows
    got = _values(V2026 / build.OPS_FILE, "Control operativo", w.OPS_FIRST, 12)
    assert len(got) == len(ops)
    for o, g in zip(ops, got):
        expected = (o.case_id, o.category, o.month, o.created, o.notified, o.state,
                    o.days_created, o.days_notified, o.alert, o.action, o.priority,
                    f"{o.case_id}|{o.category}")
        assert tuple(_date(v) for v in g) == expected


def test_committed_panel_counts(rows):
    _, _, ops, _ = rows
    ws = load_workbook(V2026 / build.OPS_FILE, data_only=True)["Panel"]
    counts = {ws.cell(n, 1).value: ws.cell(n, 2).value for n in range(8, 12)}
    assert counts == {a: sum(o.alert == a for o in ops) for a in r.ALERTS}
    assert ws["B12"].value == len(ops)


def test_committed_financial_workbook_matches_the_rules(rows):
    _, _, _, fin = rows
    got = _values(V2026 / build.FIN_FILE, "Registro", w.FIN_FIRST, 12)
    assert len(got) == len(fin)
    for f, g in zip(fin, got):
        assert (g[0], g[1], g[2], _date(g[3])) == (f.case_id, f.category, f.month, f.issued)
        assert [round(x * 100) for x in g[4:9]] == [f.base, f.expense, f.total, f.paid, f.balance]
        assert (g[9], g[10], g[11]) == (f.status, f.operational_state, f"{f.case_id}|{f.category}")
    cons = load_workbook(V2026 / build.FIN_FILE, data_only=True)["Consolidado"]
    totals = [row for row in cons.iter_rows(min_row=4, max_col=6, values_only=True) if row[0] == "Total"][0]
    assert totals[2] == len(fin) and round(totals[3] * 100) == sum(f.total for f in fin)
