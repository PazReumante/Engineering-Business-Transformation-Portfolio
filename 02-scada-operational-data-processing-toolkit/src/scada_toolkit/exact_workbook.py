"""SCADA-04: the 2018 output, recreated. One sheet per interval with every variable at exact marks.

Runs :func:`scada_toolkit.filter.select_exact` on an export and writes the workbook that the
process engineers received: a parameters sheet and, for each interval, one row per mark with
every numeric variable as read (never averaged) and a line chart.
"""
from __future__ import annotations

import argparse
import gzip
import time
from pathlib import Path

import pandas as pd

from .filter import read_scada_csv, select_exact

CHART_COLUMNS = ("feed_pressure_bar", "permeate_flow_l_min")


def _text(src) -> str:
    p = Path(src)
    return gzip.decompress(p.read_bytes()).decode() if p.suffix == ".gz" else p.read_text()


def filter_export(src, intervals=(10, 60)) -> tuple[dict, dict]:
    """``({minutes: marks}, info)``. Text columns (such as ``run``) are left out of the values."""
    t0 = time.perf_counter()
    df, tc = read_scada_csv(_text(src))
    read_s = time.perf_counter() - t0
    values = [c for c in df.columns if c != tc and pd.to_numeric(df[c].head(200), errors="coerce").notna().any()]
    stamps = pd.to_datetime(df[tc])
    sheets, summary = {}, []
    for m in intervals:
        t1 = time.perf_counter()
        out, _ = select_exact(df, tc, m, value_columns=values)
        secs = time.perf_counter() - t1
        for c in values:
            out[c] = pd.to_numeric(out[c], errors="coerce")
        out["mark"] = pd.to_datetime(out["mark"])
        sheets[m] = out
        summary.append({"minutes": m, "marks": len(out), "ok": int((out["status"] == "ok").sum()),
                        "seconds": round(secs, 2)})
    info = {"rows": len(df), "from": stamps.min(), "to": stamps.max(), "read_seconds": round(read_s, 2),
            "summary": summary}
    return sheets, info


def _cell(column: str, x, status: str):
    """Workbook value with no empty cell: a blank says why it is blank."""
    if isinstance(x, pd.Timestamp):
        return x.to_pydatetime()
    if column == "invalid_columns":
        return x or "none"
    if pd.isna(x):
        return f"no value ({status})"
    return x


def write_workbook(path, sheets: dict, info: dict) -> None:
    from openpyxl import Workbook
    from openpyxl.chart import LineChart, Reference
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "Parameters"
    rows = [("Filter", "Exact mark: one row per time mark, never averaged (as in 2018)"),
            ("From", info["from"].to_pydatetime()), ("To", info["to"].to_pydatetime()),
            ("Input readings", info["rows"]), ("Read seconds", info["read_seconds"]),
            ("Data", "NREL, Experimental Wave Desalination Data (2025), CC BY 4.0, "
                     "mhkdr.openei.org/submissions/649"),
            ("Note", "Timeline assembled: the source only has relative time per run")]
    for s in info["summary"]:
        rows += [(f"Marks every {s['minutes']} min", s["marks"]),
                 (f"Marks ok every {s['minutes']} min", s["ok"]),
                 (f"Seconds to filter every {s['minutes']} min", s["seconds"])]
    for r in rows:
        ws.append(list(r))
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 60
    for m, out in sheets.items():
        w = wb.create_sheet(f"Every {m} min")
        w.append(list(out.columns))
        for c in w[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E79")
        for row in out.itertuples(index=False):
            w.append([_cell(c, x, row.status) for c, x in zip(out.columns, row)])
        w.freeze_panes = "B2"
        w.column_dimensions["A"].width = 20
        for i in range(2, len(out.columns) + 1):
            w.column_dimensions[get_column_letter(i)].width = 15
        cols = list(out.columns)
        if all(c in cols for c in CHART_COLUMNS):
            ch = LineChart()
            ch.title = f"Feed pressure and permeate flow, every {m} min"
            ch.height, ch.width = 9, 24
            for name in CHART_COLUMNS:
                j = cols.index(name) + 1
                ch.add_data(Reference(w, min_col=j, min_row=1, max_row=w.max_row), titles_from_data=True)
            w.add_chart(ch, get_column_letter(len(cols) + 2) + "2")
    wb.save(path)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Recreate the 2018 exact-mark workbook.")
    ap.add_argument("export", help="export .csv or .csv.gz")
    ap.add_argument("out", help="output .xlsx")
    ap.add_argument("--minutes", type=int, nargs="+", default=[10, 60])
    args = ap.parse_args(argv)
    sheets, info = filter_export(args.export, args.minutes)
    write_workbook(Path(args.out), sheets, info)
    print(info["summary"], f"read {info['read_seconds']} s")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
