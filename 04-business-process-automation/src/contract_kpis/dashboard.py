"""Today's dashboard: one self-contained HTML page and two PNG views.

The HTML needs no network and no scripts: bar charts are inline SVG with a
hover title on each bar, and a table lists every value. The PNG files exist
because GitHub shows images but does not run HTML or open Excel files.
"""
from html import escape
from pathlib import Path
from typing import Dict, List, Sequence

from .agencies import NO_FINDINGS
from .catalogue import KPIS
from .pipeline import PORTFOLIO, Row

BAR = "#257de0"
BAR_DARK = "#338ced"
INK = "#191919"
INK_2 = "#666666"
SAFETY = ("K10", "K11")   # the two rates drawn as charts; every other KPI is a percentage


def _values(rows: Sequence[Row], code: str) -> Dict[str, float]:
    return {r.contract: r.value for r in rows if r.kpi == code and r.value is not None}


def _fmt(value: float) -> str:
    return f"{value:,.1f}".replace(",", " ")


def _fmt_es(value: float) -> str:
    """Spanish number format: 1.235,3."""
    return f"{value:,.1f}".replace(",", "_").replace(".", ",").replace("_", ".")


def bar_svg(title: str, values: Dict[str, float], portfolio: float) -> str:
    """Horizontal bars, one per contract, with a dashed line at the portfolio value."""
    width, left, bar_h, gap, top = 520, 92, 18, 8, 34
    plot = width - left - 70
    peak = max(list(values.values()) + [portfolio]) or 1.0
    height = top + len(values) * (bar_h + gap) + 24
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" '
             f'aria-label="{escape(title)}" class="chart">',
             f'<text x="0" y="16" class="t">{escape(title)}</text>']
    for i, (letter, value) in enumerate(values.items()):
        y = top + i * (bar_h + gap)
        w = max(plot * value / peak, 1.0)
        parts.append(f'<text x="0" y="{y + 13}" class="s">Contract {letter}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{w:.1f}" height="{bar_h}" rx="4" '
                     f'class="bar"><title>Contract {letter}: {_fmt(value)}</title></rect>')
        parts.append(f'<text x="{left + w + 6:.1f}" y="{y + 13}" class="s">{_fmt(value)}</text>')
    x = left + plot * portfolio / peak
    bottom = top + len(values) * (bar_h + gap)
    parts.append(f'<line x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{bottom}" class="ref"/>')
    parts.append(f'<text x="{x:.1f}" y="{bottom + 16}" class="s" text-anchor="middle">'
                 f'Portfolio {_fmt(portfolio)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def _no_findings(r: Row) -> bool:
    """0 of 0: OSHA left nothing to close, so there is no rate."""
    return r.numerator == 0 and r.denominator == 0


def _status(rows: Sequence[Row], letter: str, code: str) -> str:
    """A table cell: the value, "no findings (0 of 0)" or "not loaded yet", with the source on hover."""
    for r in rows:
        if r.contract == letter and r.kpi == code:
            if r.value is not None:
                return f"<td title='{escape(r.source, quote=True)}'>{_fmt(r.value)}</td>"
            text = NO_FINDINGS[1] if _no_findings(r) else "not loaded yet"
            return f"<td class='na' title='{escape(r.source, quote=True)}'>{text}</td>"
    return "<td></td>"


def html(rows: Sequence[Row], totals: Sequence[Row]) -> str:
    letters: List[str] = sorted({r.contract for r in rows})
    total = {r.kpi: r.value for r in totals if r.value is not None}
    charts = "".join(bar_svg(f"{k.name_en} ({k.unit_en()}), 2019", _values(rows, k.code),
                             total[k.code]) for k in KPIS if k.code in SAFETY)
    head = "".join(f"<th>{letter}</th>" for letter in letters) + f"<th>{PORTFOLIO}</th>"
    body = []
    for k in KPIS:
        cells = "".join(_status(rows, letter, k.code) for letter in letters)
        port = _fmt(total[k.code]) if k.code in total else "not loaded yet"
        body.append(f"<tr><th scope='row'>{k.code} {escape(k.name_en)}</th>{cells}"
                    f"<td>{port}</td><td>{escape(k.goal_en)}</td></tr>")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Contract administrator KPIs, 2019</title>
<style>
:root {{ --ink: {INK}; --ink-2: {INK_2}; --bar: {BAR}; --bg: #ffffff; --line: #e5e5e5; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --ink: #efefef; --ink-2: #9c9c9c; --bar: {BAR_DARK}; --bg: #191919; --line: #383838; }}
}}
body {{ font: 15px/1.45 system-ui, sans-serif; color: var(--ink); background: var(--bg);
       margin: 2rem auto; max-width: 980px; padding: 0 1rem; }}
h1 {{ font-size: 1.4rem; margin-bottom: .2rem; }}
p {{ color: var(--ink-2); margin-top: 0; }}
.charts {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
           gap: 1.5rem; margin: 1.5rem 0; }}
.chart {{ width: 100%; height: auto; }}
.chart .t {{ fill: var(--ink); font-weight: 600; font-size: 14px; }}
.chart .s {{ fill: var(--ink-2); font-size: 12px; }}
.chart .bar {{ fill: var(--bar); }}
.chart .ref {{ stroke: var(--ink-2); stroke-dasharray: 4 3; stroke-width: 1.5; }}
table {{ border-collapse: collapse; width: 100%; font-size: 13px; }}
th, td {{ border-bottom: 1px solid var(--line); padding: .35rem .5rem; text-align: right; }}
th[scope=row], thead th:first-child, td:last-child {{ text-align: left; }}
thead th {{ color: var(--ink-2); font-weight: 600; }}
td.na {{ color: var(--ink-2); }}
</style>
</head>
<body>
<h1>Contract administrator KPIs, 2019</h1>
<p>Seven wastewater treatment plants stand in for contracts A to G. The four KPIs keep the
codes of the original eleven-KPI file; the other seven are internal records that no plant
publishes. Discharge permit (K08): NACWA Peak Performance Awards 2020, which cover 2019.
Findings closure (K09): OSHA inspections of the same establishment, 2015 to 2019; a plant
with no finding to close shows "no findings (0 of 0)" and is not rated. Safety (K10, K11): OSHA
Injury Tracking Application, Form 300A, calendar year 2019. Hover a cell for its source. The
portfolio adds numerators and denominators; it does not average the rates.</p>
<div class="charts">{charts}</div>
<table>
<thead><tr><th>KPI</th>{head}<th>Goal</th></tr></thead>
<tbody>
{chr(10).join(body)}
</tbody>
</table>
</body>
</html>
"""


def png(rows: Sequence[Row], totals: Sequence[Row], path: Path) -> None:
    """Two bar charts side by side, one per safety rate, each with its own axis."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    total = {r.kpi: r.value for r in totals if r.value is not None}
    public = [k for k in KPIS if k.code in SAFETY]
    fig, axes = plt.subplots(1, len(public), figsize=(11, 3.8), dpi=150)
    for ax, k in zip(axes, public):
        values = _values(rows, k.code)
        letters = list(values)[::-1]
        ax.barh([f"Contract {x}" for x in letters], [values[x] for x in letters],
                color=BAR, height=0.6)
        for i, x in enumerate(letters):
            ax.annotate(_fmt(values[x]), (values[x], i), xytext=(5, 0), textcoords="offset points",
                        va="center", fontsize=9, color=INK, zorder=3,
                        bbox=dict(boxstyle="square,pad=0.1", facecolor="white", edgecolor="none"))
        ax.axvline(total[k.code], color=INK_2, linestyle="--", linewidth=1.2, zorder=2)
        ax.set_title(f"{k.name_en} ({k.unit_en()}), 2019\nportfolio {_fmt(total[k.code])} "
                     "(dashed line)", fontsize=10, color=INK, loc="left")
        ax.tick_params(colors=INK_2, labelsize=9)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.set_xlim(0, max(values.values()) * 1.2)
    fig.text(0.01, 0.01, "Source: OSHA Injury Tracking Application, Form 300A, CY2019.",
             fontsize=8, color=INK_2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path)
    plt.close(fig)


def workbook_png(rows: Sequence[Row], totals: Sequence[Row], path: Path) -> None:
    """A picture of the workbook's Dashboard sheet, with the values and colours Excel shows."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .workbook_2019 import BAD, GOOD, NO_FIGURE, admin_label, goal_label, portfolio_text

    letters = sorted({r.contract for r in rows})
    value = {(r.contract, r.kpi): r.value for r in rows}
    empty = {(r.contract, r.kpi) for r in rows if _no_findings(r)}
    total = {r.kpi: r.value for r in totals if r.value is not None}
    by_code = {k.code: k for k in KPIS}

    def state(letter: str, code: str) -> str:
        v = value[(letter, code)]
        k = by_code[code]
        if v is None or k.threshold is None:
            return ""
        return "good" if k.meets(v) else "bad"

    def share(*contracts: str) -> str:
        states = [state(x, k.code) for x in contracts for k in KPIS]
        rated = states.count("good") + states.count("bad")
        return f"{round(100 * states.count('good') / rated)} %" if rated else NO_FIGURE

    def count(*contracts: str) -> int:
        return sum(value[(x, k.code)] is not None or (x, k.code) in empty for x in contracts for k in KPIS)

    fill = {"good": GOOD["bg_color"], "bad": BAD["bg_color"]}
    ink = {"good": GOOD["font_color"], "bad": BAD["font_color"]}
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 7.6), dpi=150,
                                      gridspec_kw={"height_ratios": [7, 11]})
    for ax in (top, bottom):
        ax.axis("off")
    fig.suptitle("KPI's AdM - O&M", x=0.02, ha="left", fontsize=15, fontweight="bold", color=INK)

    def f(letter: str, code: str) -> str:
        v = value[(letter, code)]
        if (letter, code) in empty:
            return NO_FINDINGS[0]
        return NO_FIGURE if v is None else _fmt_es(v)

    head = ["Contrato"] + letters + ["Cartera"]
    body = [["Administrador/a"] + [admin_label(x) for x in letters] + [f"{len(letters)} contratos"],
            ["Estado de cumplimiento"] + [share(x) for x in letters] + [share(*letters)],
            ["Índice de frecuencia"] + [f(x, "K10") for x in letters] + [_fmt_es(total["K10"])],
            ["Índice de gravedad"] + [f(x, "K11") for x in letters] + [_fmt_es(total["K11"])],
            [f"KPIs con dato (de {len(KPIS)})"] + [str(count(x)) for x in letters]
            + [f"{count(*letters)} de {len(KPIS) * len(letters)}"]]
    t1 = top.table(cellText=body, colLabels=head, loc="upper left", cellLoc="center",
                   colWidths=[0.2] + [0.09] * (len(letters) + 1))
    t2_head = ["Código KPI"] + [k.code for k in KPIS]
    t2_body = [["Meta"] + [goal_label(k.code) for k in KPIS]]
    t2_body += [[x] + [f(x, k.code) for k in KPIS] for x in letters]
    t2_body += [["Cartera"] + [_fmt_es(total[k.code]) if k.code in total else portfolio_text(k.code)
                               for k in KPIS]]
    t2 = bottom.table(cellText=t2_body, colLabels=t2_head, loc="upper left", cellLoc="center",
                      colWidths=[0.2] + [0.14] * len(KPIS))
    bottom.set_title("RESUMEN GENERAL", loc="left", fontsize=11, fontweight="bold", color=INK)
    for table in (t1, t2):
        table.auto_set_font_size(False)
        table.set_fontsize(8.5)
        table.scale(1, 1.3)
        for (r, c), cell in table.get_celld().items():
            cell.set_edgecolor("#d9d9d9")
            if r == 0 or c == 0:
                cell.set_facecolor("#1b64be")
                cell.get_text().set_color("white")
                cell.get_text().set_fontweight("bold")
    for i, code in ((3, "K10"), (4, "K11")):
        for j, letter in enumerate(letters, 1):
            s = state(letter, code)
            t1[i, j].set_facecolor(fill[s])
            t1[i, j].get_text().set_color(ink[s])
    for i, letter in enumerate(letters, 2):
        for j, k in enumerate(KPIS, 1):
            s = state(letter, k.code)
            if s:
                t2[i, j].set_facecolor(fill[s])
                t2[i, j].get_text().set_color(ink[s])
            else:
                t2[i, j].get_text().set_color(INK_2)
    for j in range(1, len(KPIS) + 1):
        t2[1, j].get_text().set_fontstyle("italic")
        t2[len(letters) + 2, j].get_text().set_fontweight("bold")
    t2[len(letters) + 2, 0].set_facecolor("white")
    t2[len(letters) + 2, 0].get_text().set_color(INK)
    fig.text(0.02, 0.035, f"Verde: cumple la meta. Rojo: no la cumple. {NO_FINDINGS[0]}: OSHA no dejó "
             "nada que cerrar, así que no se evalúa. Los códigos son los del archivo original de 11 KPIs.",
             fontsize=8, color=INK_2)
    fig.text(0.02, 0.012, "Permiso: premios NACWA 2020 (año 2019). Hallazgos: inspecciones OSHA. "
             "Seguridad: OSHA Form 300A 2019, con la meta del sector.", fontsize=8, color=INK_2)
    fig.savefig(path)
    plt.close(fig)
