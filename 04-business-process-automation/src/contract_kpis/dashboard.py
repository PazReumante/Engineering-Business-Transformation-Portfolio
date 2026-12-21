"""Today's dashboard: one self-contained HTML page and two PNG views.

The HTML needs no network and no scripts: bar charts are inline SVG with a
hover title on each bar, and a table lists every value. The PNG files exist
because GitHub shows images but does not run HTML or open Excel files.
"""
from html import escape
from pathlib import Path
from typing import Dict, List, Sequence

from .catalogue import KPIS, PENDING, PUBLIC
from .pipeline import PORTFOLIO, Row

BAR = "#257de0"
BAR_DARK = "#338ced"
INK = "#191919"
INK_2 = "#666666"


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


def _status(rows: Sequence[Row], letter: str, code: str) -> str:
    for r in rows:
        if r.contract == letter and r.kpi == code:
            if r.value is not None:
                return _fmt(r.value)
            return "pending" if r.data_status == PENDING else "no public data"
    return ""


def html(rows: Sequence[Row], totals: Sequence[Row]) -> str:
    letters: List[str] = sorted({r.contract for r in rows})
    total = {r.kpi: r.value for r in totals if r.value is not None}
    charts = "".join(bar_svg(f"{k.name_en} ({k.unit_en()}), 2019", _values(rows, k.code),
                             total[k.code]) for k in KPIS if k.data_status == PUBLIC)
    head = "".join(f"<th>{letter}</th>" for letter in letters) + f"<th>{PORTFOLIO}</th>"
    body = []
    for k in KPIS:
        cells = "".join(f"<td>{_status(rows, letter, k.code)}</td>" for letter in letters)
        port = _fmt(total[k.code]) if k.code in total else ""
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
</style>
</head>
<body>
<h1>Contract administrator KPIs, 2019</h1>
<p>Seven wastewater treatment plants stand in for contracts A to G. Safety figures:
OSHA Injury Tracking Application, Form 300A, calendar year 2019 (public U.S. federal data).
The portfolio adds numerators and denominators; it does not average the rates.</p>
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
    public = [k for k in KPIS if k.data_status == PUBLIC]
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
    """A picture of the workbook's Dashboard sheet, with the values Excel computes."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .workbook_2019 import admin_label

    f = _values(rows, "K10")
    g = _values(rows, "K11")
    count = {letter: sum(1 for r in rows if r.contract == letter and r.value is not None)
             for letter in f}
    total = {r.kpi: r.value for r in totals if r.value is not None}
    cells = [[letter, admin_label(letter), _fmt_es(f[letter]), _fmt_es(g[letter]),
              str(count[letter]), f"Ver Contrato {letter}"] for letter in f]
    cells.append(["Cartera", "", _fmt_es(total["K10"]), _fmt_es(total["K11"]), "", ""])
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
    ax.axis("off")
    ax.set_title("Evaluación de administradores de contrato · 2019", loc="left",
                 fontsize=12, color=INK, fontweight="bold")
    table = ax.table(cellText=cells, colLabels=["Contrato", "Administrador/a",
                     "Índice de frecuencia", "Índice de gravedad", "KPIs con dato (de 11)",
                     "Hoja"], loc="center", cellLoc="left")
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.35)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#d9d9d9")
        if r == 0:
            cell.set_facecolor("#1b64be")
            cell.get_text().set_color("white")
        elif c == 5 and r <= len(f):
            cell.get_text().set_color("#1757ac")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
