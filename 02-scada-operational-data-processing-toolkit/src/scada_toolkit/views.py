"""SCADA-04: PNG views of the outputs, so the results can be read on GitHub without Excel.

GitHub does not preview ``.xlsx`` files, so each workbook gets an image of what it holds:

- ``output-2018-exact-marks.png``: the first rows of the 10-minute sheet and its chart;
- ``output-today-ro-indicators.png``: measured vs normalised permeate flow and salt passage;
- ``cleaning-rule-eswrt.png``: normalised DP per train, the 15 % threshold and the real cleanings;
- ``panel-2018-recreation.png``: the macro panel of ``version-2018-excel-filter/scada-reconstructed-workbook.xlsm``,
  drawn from the workbook's own cells, with its two buttons.

Run ``python -m scada_toolkit.views`` from the project folder. The two 2018 views go to ``version-2018-excel-filter/``
and the two views of today's version go to ``version-today-analyzer/``; ``--out`` puts all four in one folder.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import cleaning_rule, exact_workbook, ro_kpis

PROJECT = Path(__file__).resolve().parents[2]
V2018 = PROJECT / "version-2018-excel-filter"
TODAY = PROJECT / "version-today-analyzer"
WORKBOOK = V2018 / "scada-reconstructed-workbook.xlsm"
NAVY, COPPER, GREY, RED = "#1F3B57", "#B5793A", "#8C8C8C", "#B22222"
TABLE_COLUMNS = {"mark": "Mark", "feed_flow_l_min": "Feed flow\n(L/min)",
                 "feed_pressure_bar": "Feed pressure\n(bar)", "feed_conductivity_uscm": "Feed cond.\n(uS/cm)",
                 "feed_temperature_c": "Temp.\n(°C)", "permeate_conductivity_uscm": "Permeate cond.\n(uS/cm)",
                 "permeate_flow_l_min": "Permeate flow\n(L/min)"}


def _plt():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    return plt


def exact_marks_view(marks: pd.DataFrame, path, minutes: int = 10, rows: int = 12) -> Path:
    """Table with the first ``rows`` marks and a chart of feed pressure and permeate flow."""
    plt = _plt()
    cols = [c for c in TABLE_COLUMNS if c in marks.columns]
    head = marks[cols].head(rows)
    cells = [[r["mark"].strftime("%Y-%m-%d %H:%M"), *[f"{r[c]:,.2f}" for c in cols[1:]]]
             for _, r in head.iterrows()]
    fig = plt.figure(figsize=(11, 7.6))
    ax_t = fig.add_axes((0.02, 0.52, 0.96, 0.42))
    ax_t.axis("off")
    ax_t.set_title(f'Sheet "Every {minutes} min": first {len(head)} of {len(marks)} rows, one exact reading per mark',
                   loc="left")
    table = ax_t.table(cellText=cells, colLabels=[TABLE_COLUMNS[c] for c in cols], loc="upper center",
                       cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.25)
    for (r, _), cell in table.get_celld().items():
        if r == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="white")
            cell.set_height(cell.get_height() * 1.6)
    ax = fig.add_axes((0.07, 0.08, 0.85, 0.36))
    ax.set_title(f"Chart of the sheet: feed pressure and permeate flow every {minutes} minutes", loc="left")
    ax.plot(marks["mark"], marks["feed_pressure_bar"], color=NAVY, lw=1.1, label="Feed pressure (bar)")
    ax.set_ylabel("bar")
    ax2 = ax.twinx()
    ax2.plot(marks["mark"], marks["permeate_flow_l_min"], color=COPPER, lw=1.1, label="Permeate flow (L/min)")
    ax2.set_ylabel("L/min")
    ax2.spines["right"].set_visible(True)
    fig.legend(loc="lower center", ncol=2, frameon=False)
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return Path(path)


def ro_indicators_view(ind: pd.DataFrame, path) -> Path:
    """Measured vs normalised permeate flow and salt passage, valid windows only."""
    plt = _plt()
    ok = ind[ind["quality"] == "ok"].reset_index(drop=True)
    cv = lambda s: s.std() / s.mean() * 100  # noqa: E731
    fig, axs = plt.subplots(2, 1, figsize=(11, 6.4), sharex=True)
    pairs = (("permeate_flow_l_min", "normalised_permeate_flow_l_min", "Permeate flow (L/min)"),
             ("salt_passage_pct", "normalised_salt_passage_pct", "Salt passage (%)"))
    for ax, (raw, norm, label) in zip(axs, pairs):
        ax.plot(ok.index, ok[raw], color=GREY, lw=1, label=f"Measured (variation {cv(ok[raw]):.1f} %)")
        ax.plot(ok.index, ok[norm], color=NAVY, lw=1.6, label=f"Normalised (variation {cv(ok[norm]):.1f} %)")
        ax.set_ylabel(label)
        ax.legend(loc="best", frameon=True, framealpha=0.9)
    axs[0].set_title(f"Today's version: {len(ok)} valid 10-minute windows of {len(ind)}, "
                     "normalised to the first valid windows (ASTM D4516 style)", loc="left")
    axs[-1].set_xlabel("Valid window (in time order; windows with low coverage or low NDP are left out)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return Path(path)


def cleaning_rule_view(daily: pd.DataFrame, cip: pd.DataFrame, path,
                       threshold: float = cleaning_rule.THRESHOLD) -> Path:
    """Normalised DP rise per train, the threshold and the real cleanings. Gaps over 7 days are not joined."""
    plt = _plt()
    trains = sorted(daily["train"].unique())
    fig, axs = plt.subplots(len(trains), 1, figsize=(11, 2.3 * len(trains) + 0.8), sharex=True, squeeze=False)
    for ax, train in zip(axs[:, 0], trains):
        t = daily[daily["train"] == train].sort_values("day_index")
        s = (t.set_index("day_index")["dp_pct"] * 100).dropna()
        breaks = s.index.to_series().diff().gt(7)
        gaps = pd.Series(float("nan"), index=s.index[breaks.to_numpy()] - 0.5)
        s = pd.concat([s, gaps]).sort_index()
        ax.plot(s.index, s.to_numpy(), color=NAVY, lw=1)
        ax.axhline(threshold * 100, color=RED, ls="--", lw=1)
        for x in cip[cip["train"] == train]["day_index"]:
            ax.axvline(x, color=GREY, lw=0.9)
        ax.set_ylabel(f"Train {train}\nDP rise %")
    axs[0, 0].set_title(f"ESWRT plant: normalised DP rise vs baseline, {threshold:.0%} threshold (red) "
                        "and real cleanings (grey)", loc="left")
    axs[-1, 0].set_xlabel("Day index (the deposit publishes no dates)")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return Path(path)


PANEL_ROWS = (1, 2, 4, 5, 6, 7, 9, 10, 11, 13, 14, 15, 16, 18, 22)
PANEL_BUTTONS = {5: "Load file", 10: "Accept"}


def panel_view(workbook, path) -> Path:
    """Draw the 'Filter' sheet of the macro workbook: labels, entry cells and the two buttons."""
    from openpyxl import load_workbook
    from matplotlib.patches import FancyBboxPatch, Rectangle

    ws = load_workbook(workbook, keep_vba=False)["Filter"]
    plt = _plt()
    fig, ax = plt.subplots(figsize=(10, 6.2))
    ax.set_xlim(0, 100)
    ax.set_ylim(26, 0)
    ax.axis("off")
    for r in PANEL_ROWS:
        a, b = ws[f"A{r}"].value, ws[f"B{r}"].value
        if r == 1:
            ax.text(1, r, a, fontsize=14, weight="bold", color=NAVY, va="center")
        elif r == 2:
            ax.text(1, r, a, fontsize=9, style="italic", color=GREY, va="center")
        elif r in (4, 9, 13):
            ax.add_patch(Rectangle((1, r - 0.45), 58, 0.9, color=NAVY))
            ax.text(2, r, a, color="white", weight="bold", va="center")
        elif r == 18:
            ax.text(2, r, a, color=NAVY, va="center")
            ax.add_patch(Rectangle((30, r - 0.45), 68, 2.8, facecolor="#EDF1F5", edgecolor="#B8C4D0"))
            ax.text(31, r, b, va="center")
        elif r == 22:
            ax.text(1, r, a, fontsize=8.5, color=GREY, va="top", wrap=True)
        else:
            ax.text(2, r, a, color=NAVY, va="center")
            fill = "#EDF1F5" if r == 5 else "#FFF5D6"
            ax.add_patch(Rectangle((30, r - 0.45), 29, 0.9, facecolor=fill, edgecolor="#D9B44A", lw=0.8))
            if b not in (None, ""):
                ax.text(58 if isinstance(b, (int, float)) else 31, r, str(b), va="center",
                        ha="right" if isinstance(b, (int, float)) else "left")
        if r in PANEL_BUTTONS:
            ax.add_patch(FancyBboxPatch((63, r - 0.55), 20, 1.1, boxstyle="round,pad=0.1",
                                        facecolor="#E6E6E6", edgecolor="#7F7F7F"))
            ax.text(73, r, PANEL_BUTTONS[r], ha="center", va="center", weight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
    return Path(path)


def build_all(out_dir=None, data_dir=PROJECT / "data") -> list[Path]:
    """Write the four views. Without ``out_dir`` each view goes to the folder of its version."""
    if out_dir is None:
        old, new = V2018, TODAY
    else:
        old = new = Path(out_dir)
    for d in {old, new}:
        d.mkdir(parents=True, exist_ok=True)
    export = Path(data_dir) / "nrel_export.csv.gz"
    sheets, _ = exact_workbook.filter_export(export, (10,))
    _, ind, _ = ro_kpis.run(export)
    daily, cip = cleaning_rule.load(Path(data_dir) / "eswrt")
    return [exact_marks_view(sheets[10], old / "output-2018-exact-marks.png"),
            ro_indicators_view(ind, new / "output-today-ro-indicators.png"),
            cleaning_rule_view(daily, cip, new / "cleaning-rule-eswrt.png"),
            panel_view(WORKBOOK, old / "panel-2018-recreation.png")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Write PNG views of the SCADA outputs.")
    ap.add_argument("--out", default=None, help="one folder for all four views (default: each version folder)")
    ap.add_argument("--data", default=str(PROJECT / "data"))
    args = ap.parse_args(argv)
    for p in build_all(args.out, args.data):
        print(p)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
