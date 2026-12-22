"""The 2026 version: the original control files, published without brand or names."""
import csv
import re
import warnings
import zipfile
from pathlib import Path

import pytest
from openpyxl import load_workbook

V2026 = Path(__file__).resolve().parents[1] / "version-2026-excel-control"
OPS = V2026 / "Control_Operativo_Tasaciones_2026.xlsx"
FIN = V2026 / "Control_Facturacion_Tasaciones_2026.xlsx"
DECKS = sorted((V2026 / "presentations").glob("*.pptx"))
REPORT = V2026 / "report" / "Informe_Dashboard_Control_Facturacion_Tasaciones.docx"
OFFICE = [OPS, FIN, *DECKS, REPORT]
PALETTE = {"F4F6F3", "FFFFFF", "2D4A3E", "1C2B24", "C8D5C0", "D4A574"}
# Names of the former employer, its group companies and systems, and of the providers.
# Matched case-insensitively against every part of every file.
BANNED = re.compile(r"a?p+raisal|clikalia|\bclk\b|clicpiso|clicoffice|datacentral|viriato|caixa"
                    r"|gesvalt|krata|euroval|tasaib|tecnitasa|gloval", re.I)


def _book(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # slicers and timelines are kept but not read by openpyxl
        return load_workbook(path)


def _texts(path):
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            yield name, z.read(name).decode("utf-8", "ignore")


def test_operational_workbook_keeps_its_sheets_and_formulas():
    wb = _book(OPS)
    assert wb.sheetnames == ["Control Operativo Tasaciones", "ARRAS VENTA 01-07", "Hoja2", "Dashboard"]
    ws = wb["Control Operativo Tasaciones"]
    formulas = sum(isinstance(c.value, str) and c.value.startswith("=") for row in ws.iter_rows() for c in row)
    assert formulas >= 1200
    assert set(ws.tables) == {"proceso_tasaciones", "ControlOperativoTasaciones"}
    assert len(ws.data_validations.dataValidation) == 6


def test_financial_workbook_keeps_its_sheets_pivots_and_slicers():
    wb = _book(FIN)
    assert [s.strip() for s in wb.sheetnames] == ["TASACIONES_BUY", "COD_SOCIEDAD", "CON_TAS", "PARTICULAR_SELL",
                                                  "Lista validación datos"]
    with zipfile.ZipFile(FIN) as z:
        names = z.namelist()
    assert sum(n.startswith("xl/pivotTables/pivotTable") for n in names) == 1
    assert sum(n.startswith("xl/slicers/") for n in names) == 2
    assert sum(n.startswith("xl/timelines/") for n in names) == 1


def test_rebate_is_out_of_the_financial_files():
    fin_deck = V2026 / "presentations" / "Control_Facturacion_Tasaciones_2026.pptx"
    for path in (FIN, fin_deck):
        for name, text in _texts(path):
            assert "rappel" not in text.lower(), f"{path.name}:{name}"
    ws = _book(FIN)["TASACIONES_BUY"]
    assert [c.value for c in ws[8]][-2:] == ["Registro sistema central", "Registro CO"]


REGISTERS = [
    (OPS, "Control Operativo Tasaciones", "B6:O62"),
    (OPS, "ARRAS VENTA 01-07", "A1:I83"),
    (FIN, "TASACIONES_BUY", "A8:N59"),
    (FIN, "COD_SOCIEDAD", "A1:B54"),
    (FIN, "PARTICULAR_SELL", "B4:K7"),
]


@pytest.mark.parametrize("path,sheet,area", REGISTERS, ids=[f"{s}!{a}" for _, s, a in REGISTERS])
def test_registers_have_no_empty_cells(path, sheet, area):
    ws = _book(path)[sheet]
    empty = [c.coordinate for row in ws[area] for c in row
             if c.value is None or (isinstance(c.value, str) and not c.value.strip())]
    assert empty == []


def test_day_counts_and_orders_count_read_only_dates():
    wb = _book(OPS)
    ws = wb["Control Operativo Tasaciones"]
    for r in range(7, 251):
        assert ws[f"J{r}"].value == f'=IF($B{r}="","",IF(ISNUMBER($F{r}),TODAY()-$F{r},""))'
        assert ws[f"K{r}"].value == f'=IF($B{r}="","",IF(ISNUMBER($I{r}),TODAY()-$I{r},""))'
    assert "ISNUMBER('Control Operativo Tasaciones'!$I$7:$I$250)" in wb["Dashboard"]["C13"].value


@pytest.mark.parametrize("path", [OPS, FIN], ids=lambda p: p.name)
def test_no_local_file_path_survives(path):
    for name, text in _texts(path):
        assert not re.search(r"[A-Z]:\\Users|\\Downloads\\", text), name


@pytest.mark.parametrize("path", OFFICE, ids=lambda p: p.name)
def test_no_brand_or_provider_name_survives(path):
    for name, text in _texts(path):
        assert not BANNED.search(text), f"{path.name}:{name}"


@pytest.mark.parametrize("path", DECKS, ids=lambda p: p.name)
def test_presentations_have_no_pictures_and_use_the_palette(path):
    with zipfile.ZipFile(path) as z:
        assert not [n for n in z.namelist() if n.startswith("ppt/media/") and not n.endswith("/")]
        colours = set()
        for n in z.namelist():
            if n.startswith(("ppt/slides/slide", "ppt/charts/chart")) and n.endswith(".xml"):
                text = z.read(n).decode()
                assert "<p:pic>" not in text
                colours |= set(re.findall(r'srgbClr val="([0-9A-F]{6})"', text))
    assert colours <= PALETTE, colours - PALETTE


def test_manual_metadata_has_no_brand():
    # Page text is compressed; this checks the uncompressed metadata, where a brand would linger.
    pdf = (V2026 / "manual" / "Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf").read_bytes()
    assert not BANNED.search(pdf.decode("latin-1"))
    assert b"/Metadata" not in pdf


def test_two_presentations_manual_and_report():
    assert [p.name for p in DECKS] == ["Control_Facturacion_Tasaciones_2026.pptx", "Control_Operativo_Tasaciones_2026.pptx"]
    assert [p.name for p in (V2026 / "manual").iterdir()] == ["Modelo_y_procedimiento_de_Control_Operativo_y_Financiero_2026.pdf"]
    assert REPORT.exists()


PLACSP = Path(__file__).resolve().parents[1] / "data" / "placsp"


def _csv(name):
    with open(PLACSP / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_billing_amounts_and_dates_are_the_public_lots():
    lots = {(x["sheet"], int(x["row"])): x for x in _csv("billing_lots.csv")}
    ws = _book(FIN)["TASACIONES_BUY"]
    par = _book(FIN)["PARTICULAR_SELL"]
    assert len(lots) == 54
    for (sheet, row), x in lots.items():
        assert 100 <= float(x["award_excl_vat"]) <= 700
        assert x["latest_record"] == max(d for d in (x["awarded"], x["formalized"], x["updated"]) if d[:1].isdigit())
        if sheet == "TASACIONES_BUY":
            amount, issued, last = ws[f"F{row}"].value, ws[f"E{row}"].value, ws[f"K{row}"].value
            assert last.date().isoformat() == x["latest_record"]
        else:
            amount, issued = par[f"H{row}"].value, par[f"F{row}"].value
        assert amount == pytest.approx(float(x["award_excl_vat"]))
        assert issued.date().isoformat() == x["awarded"]


def test_operational_dates_and_states_are_the_public_contracts():
    state = {"PRE": "Pendiente consulta", "PUB": "Consulta enviada", "EV": "Informe en curso",
             "ADJ": "Informe recibido", "RES": "Completado"}
    wb = _book(OPS)
    rows = _csv("operations_contracts.csv")
    assert len(rows) == 117
    for x in rows:
        ws, r = wb[x["sheet"]], int(x["row"])
        if x["sheet"] == "Control Operativo Tasaciones":
            assert ws[f"F{r}"].value.date().isoformat() == x["published"]
            assert ws[f"H{r}"].value == state[x["status"]]
            alta = ws[f"I{r}"].value
            assert (alta == "Pendiente") if x["awarded"] == "none in feed" else alta.date().isoformat() == x["awarded"]
        else:
            assert ws[f"C{r}"].value.date().isoformat() == x["published"]
            assert ws[f"I{r}"].value == "PLACSP, expediente " + x["contract_folder_id"]


def test_public_extracts_carry_no_names_or_contacts():
    for name in ("billing_lots.csv", "operations_contracts.csv"):
        text = (PLACSP / name).read_text(encoding="utf-8")
        assert "@" not in text and not re.search(r"\b\d{9}\b", text)
        assert all(v.strip() for row in _csv(name) for v in row.values())
