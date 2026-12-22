"""The process analyzer in version-today-process-analyzer/.

The page runs in a browser; its engine, motor.js, is pure JavaScript and runs
here under Node, which GitHub's runners include. The demo files are rebuilt
from the public log and the engine's reconciliation is compared with check
C08 of opcontrol.checks on the same cohort.
"""
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "version-today-process-analyzer"
sys.path.insert(0, str(WEB))
import build_demo  # noqa: E402

from opcontrol import checks  # noqa: E402

NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="Node is not installed")

RUN = r"""
const M = require(process.argv[1] + '/motor.js'), fs = require('fs');
const d = process.argv[1] + '/demo/';
const ev = M.leerCSV(fs.readFileSync(d + 'events-2009q1.csv', 'utf8'));
const cols = M.sugerirColumnas(ev.cabeceras);
const corte = M.leerFecha('2009-06-30');
const casos = M.construirCasos(ev, cols, { corte });
const regla = { cerradas: ['Payment'], bloqueadas: ['Send for Credit Collection', 'Insert Date Appeal to Prefecture', 'Send Appeal to Prefecture', 'Appeal to Judge'], plazo: 60, plazos: { 'Create Fine': 90 }, margen: 10 };
const al = M.alertas(casos, corte, regla);
const A = M.leerCSV(fs.readFileSync(d + 'recorded-totals-2009q1.csv', 'utf8'));
const B = M.leerCSV(fs.readFileSync(d + 'payments-2009q1.csv', 'utf8'));
const todos = M.construirCasos(ev, cols, {});
const out = {
  cols, casos: casos.length, alertas: M.contarAlertas(al), primera: al[0],
  calidad: M.calidad(ev, cols, { hoy: M.leerFecha('2026-12-22') }),
  fuera: M.posterioresAlCorte(ev, cols, corte),
  tr: M.transiciones(todos).map(x => [x.de, x.a, x.veces, x.mediana]),
  variantes: M.variantes(casos, 3).total,
  con: M.conciliar(A, { clave: 0, importe: 1 }, B, { clave: 0, importe: 2 }, 0),
  fechas: ['2009-06-30', '30/06/2009', '06/30/2009', '31/02/2009', '45000', 'x'].map(s => [M.leerFecha(s, 'dmy'), M.leerFecha(s, 'mdy')]),
  importes: ['1.234,56', '1,234.56', '325.50 €', '-12', 'abc', ''].map(M.leerImporte),
  dup: M.conciliar(M.leerCSV('k,v\na,10\na,5\nb,3\nc,0\n'), { clave: 0, importe: 1 }, M.leerCSV('k,v\nb,1\nb,2\nz,4\nq,\n'), { clave: 0, importe: 1 }, 0),
  q: M.calidad(M.leerCSV('c,a,f\nx,A,2026-01-02\nx,A,2026-01-02\nx,B,2026-01-01\n,B,2026-01-05\ny,,bad\ny,C,2099-01-01\n'), { caso: 0, actividad: 1, fecha: 2 }, { hoy: M.leerFecha('2026-12-22') }),
  csv: M.aCSV(['a', 'b'], [['x,y', 'he said "hi"']]),
};
out.qAfectadas = out.q.filasAfectadas;
console.log(JSON.stringify(out));
"""


@pytest.fixture(scope="module")
def engine():
    res = subprocess.run([NODE, "-e", RUN, str(WEB)], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_demo_files_are_rebuilt_from_the_public_log():
    built = build_demo.build()
    for name, text in built.items():
        assert (WEB / "demo" / name).read_text(encoding="utf-8") == text, name


def test_every_local_file_the_page_loads_exists():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    local = set(re.findall(r"""src="([^"#:]+)\"""", html)) | set(re.findall(r"'(demo/[^']+)'", html))
    assert {"motor.js", "demo/events-2009q1.csv", "demo/recorded-totals-2009q1.csv", "demo/payments-2009q1.csv"} <= local
    for rel in local:
        assert (WEB / rel).is_file(), rel


def test_page_sends_nothing_to_a_server():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert "method:" not in html and "XMLHttpRequest" not in html and "sendBeacon" not in html
    assert html.count("fetch(") == 1  # only the three demo files
    urls = re.findall(r"https://[^\s\"'`)<]+", html)
    assert urls and all(u.startswith(("https://fonts.g", "https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/",
                                      "https://doi.org/")) for u in urls)


@needs_node
def test_page_has_both_languages_with_the_same_keys():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    used = set(re.findall(r'data-i="([^"]+)"', html))
    block = "const T = {" + html.split("const T = {", 1)[1].split("\n};", 1)[0] + "\n};"
    code = block + "console.log(JSON.stringify({es: Object.keys(T.es), en: Object.keys(T.en)}));"
    keys = json.loads(subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout)
    assert set(keys["es"]) == set(keys["en"])
    assert used <= set(keys["es"])


@needs_node
def test_columns_are_recognised(engine):
    assert engine["cols"] == {"caso": 0, "actividad": 1, "fecha": 2}


@needs_node
def test_demo_is_clean_and_counts_add_up(engine):
    assert [q["filas"] for q in engine["calidad"]] == [0, 0, 0, 0, 0, 0]
    assert engine["casos"] == 2611
    assert sum(engine["alertas"].values()) == 2611
    assert engine["fuera"] > 0
    assert engine["alertas"]["Urgente"] > 0 and engine["alertas"]["Bloqueado"] > 0
    assert engine["primera"]["alerta"] in ("Urgente", "Bloqueado")


@needs_node
def test_reconciliation_matches_check_c08_on_the_cohort(engine, cases):
    start, end = dt.date(2009, 1, 1), dt.date(2009, 3, 31)
    cohort = [c for c in cases.values() if c.created and start <= c.created <= end]
    expected = sorted(f.case_id for f in checks.run(cohort) if f.check_id == "C08")
    con = engine["con"]
    assert con["claves"] == len(cohort)
    assert sorted(x["clave"] for x in con["filas"]) == expected
    assert con["cuadra"] == len(cohort) - len(expected)
    assert con["ilegiblesA"] == 0 and con["ilegiblesB"] == 0
    for x in con["filas"]:
        c = cases[x["clave"]]
        assert x["a"] == c.total_payment_recorded and x["b"] == c.paid()


@needs_node
def test_stage_times_match_the_log(engine, cases):
    tr = {(d, a): (n, med) for d, a, n, med in engine["tr"]}
    start, end = dt.date(2009, 1, 1), dt.date(2009, 3, 31)
    gaps = sorted((c.sent - c.created).days for c in cases.values()
                  if c.created and start <= c.created <= end and c.sent)
    n, med = tr[("Create Fine", "Send Fine")]
    assert n <= len(gaps)  # a payment in between breaks the direct step
    assert med >= 90  # mailing takes longer than the 90-day target in this cohort


@needs_node
def test_dates_and_amounts(engine):
    day = 86400000
    t = 1246320000000  # 2009-06-30 UTC
    assert engine["fechas"][0] == [t, t]
    assert engine["fechas"][1] == [t, None]
    assert engine["fechas"][2] == [None, t]
    assert engine["fechas"][3] == [None, None]
    assert engine["fechas"][4][0] == (45000 - 25569) * day
    assert engine["fechas"][5] == [None, None]
    assert engine["importes"] == [123456, 123456, 32550, -1200, None, None]


@needs_node
def test_reconciliation_types(engine):
    rows = {x["clave"]: x["tipo"] for x in engine["dup"]["filas"]}
    assert rows["a"] == "Duplicado en A"
    assert "b" not in rows  # 1 + 2 = 3
    assert "c" not in rows  # zero expected, nothing paid
    assert rows["z"] == "Solo en B"
    assert engine["dup"]["ilegiblesB"] == 1


@needs_node
def test_quality_checks(engine):
    q = {x["id"]: x["filas"] for x in engine["q"]}
    assert q == {"Q01": 1, "Q02": 1, "Q03": 1, "Q04": 1, "Q05": 1, "Q06": 1}
    assert engine["qAfectadas"] == 5  # row 6 fails Q02 and Q03


@needs_node
def test_csv_export_quotes(engine):
    assert engine["csv"] == 'a,b\n"x,y","he said ""hi"""\n'
