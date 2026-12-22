"""SCADA-03 -- exact-mode temporal filter (implements docs/temporal-contract.md).

``select_exact`` reduces a high-frequency series (typically 1 Hz) to the marks
``start + k * interval`` of the half-open window ``[start, end)``. It only
returns rows whose timestamp is *exactly* a mark: it never picks the nearest,
previous, next or an interpolated row. Invalid values are reported, never
replaced. The case runs it on public reverse-osmosis data (NREL, ESWRT).
"""
from __future__ import annotations

import argparse
import csv
import io
import math
import sys
from pathlib import Path

import pandas as pd

__all__ = [
    "AmbiguousTimestampError", "HeaderNotFoundError", "read_scada_csv",
    "select_exact", "export_csv", "SENTINEL", "main",
]

SENTINEL = -9999.0
HEADER_SCAN_LINES = 50
SINGLE_TS_NAMES = ("timestamp", "datetime", "date_time", "fecha_hora")
PAIR_TS_NAMES = (("date", "time"), ("fecha", "hora"))
_DATE_FMTS = ("%Y-%m-%d", "%d/%m/%Y")
_TIME_FMTS = ("%H:%M:%S", "%H:%M:%S.%f")
_SEPS = (" ", "T")
_TS_FMTS = tuple(f"{d}{s}{t}" for d in _DATE_FMTS for s in _SEPS for t in _TIME_FMTS)
STATUSES = ("ok", "missing", "conflict", "invalid_value")


class HeaderNotFoundError(ValueError):
    """No header with a timestamp source in the first HEADER_SCAN_LINES lines."""


class AmbiguousTimestampError(ValueError):
    """More than one timestamp source and none chosen explicitly."""


# ---------------------------------------------------------------- reading
def _sources(header: list[str]) -> list:
    low = [h.strip().lower() for h in header]
    found: list = [n for n in SINGLE_TS_NAMES if n in low]
    found += [p for p in PAIR_TS_NAMES if p[0] in low and p[1] in low]
    return found


def read_scada_csv(source: str | Path, timestamp: str | tuple[str, str] | None = None):
    """Read a CSV (path or text) whose header may be shifted (contract 3.1-3.2).

    Returns ``(df, time_col)``: all cells as stripped strings, ``time_col`` a
    lower-case column name or a ``(date, time)`` pair of lower-case names.
    """
    text = Path(source).read_text() if isinstance(source, Path) or (
        isinstance(source, str) and "\n" not in source and Path(source).is_file()
    ) else str(source)
    lines = list(csv.reader(io.StringIO(text)))
    for i, cells in enumerate(lines[:HEADER_SCAN_LINES]):
        found = _sources(cells)
        if not found:
            continue
        if timestamp is None:
            if len(found) > 1:
                raise AmbiguousTimestampError(f"candidate timestamp sources: {found}")
            chosen = found[0]
        else:
            chosen = timestamp.lower() if isinstance(timestamp, str) else (
                timestamp[0].lower(), timestamp[1].lower())
            if chosen not in found:
                raise ValueError(f"requested source {timestamp!r} not in header {cells}")
        header = [c.strip().lower() for c in cells]
        n = len(header)
        body = [(r + [""] * n)[:n] for r in lines[i + 1:] if any(c.strip() for c in r)]
        df = pd.DataFrame([[c.strip() for c in r] for r in body], columns=header, dtype=object)
        return df, chosen
    raise HeaderNotFoundError(f"no timestamp header in first {HEADER_SCAN_LINES} lines")


def _parse_ts(s: pd.Series) -> pd.Series:
    """Strict parse (contract 3.3); anything else is NaT, never reinterpreted."""
    s = s.astype(str).str.strip()
    out = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    for fmt in _TS_FMTS:
        todo = out.isna()
        if not todo.any():
            break
        out[todo] = pd.to_datetime(s[todo], format=fmt, errors="coerce")
    return out


def _timestamps(df: pd.DataFrame, time_col) -> pd.Series:
    low = {str(c).lower(): c for c in df.columns}

    def col(name: str) -> pd.Series:
        if name.lower() not in low:
            raise KeyError(f"column {name!r} not in DataFrame")
        s = df[low[name.lower()]]
        return s

    if isinstance(time_col, (tuple, list)):
        d, t = col(time_col[0]), col(time_col[1])
        s = d.astype(str).str.strip() + " " + t.astype(str).str.strip()
        return _parse_ts(s)
    s = col(time_col)
    if pd.api.types.is_datetime64_any_dtype(s):
        return pd.to_datetime(s)
    return _parse_ts(s)


# ---------------------------------------------------------------- filter
def _num(s: str) -> float | None:
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(v) else v


def _bad(v: float | None, rng) -> bool:
    if v is None or v == SENTINEL:
        return True
    return rng is not None and not (rng[0] <= v <= rng[1])


def select_exact(df: pd.DataFrame, time_col, interval_min: int,
                 start=None, end=None, *, value_columns=None, ranges=None):
    """Exact-mode filter. Returns ``(selected, report)``.

    ``time_col``: column name, or ``(date_col, time_col)`` pair.
    ``interval_min``: step in minutes (10 and 60 are the contract's steps; any
    positive step dividing the window is accepted). ``start``/``end`` delimit
    the half-open window; if ``start`` is None it is the first valid timestamp
    floored to the step, if ``end`` is None it is just after the last valid one.
    ``value_columns`` defaults to every column that is not a timestamp source.
    ``ranges``: ``{column: (lo, hi)}`` plausible ranges (inclusive).

    ``selected`` has one row per mark: ``mark``, ``status`` (ok | missing |
    conflict | invalid_value), ``invalid_columns`` (``;``-joined) and the value
    columns as floats (NaN when absent, in conflict or non-numeric). Values of
    ``invalid_value`` marks are returned as read, never replaced.
    """
    step = pd.Timedelta(minutes=interval_min)
    if interval_min is None or interval_min <= 0:
        raise ValueError("interval_min must be positive")
    ts = _timestamps(df, time_col)
    valid = ts.notna()
    if start is None:
        if not valid.any():
            raise ValueError("no valid timestamp: give an explicit start and end")
        start = ts[valid].min().floor(step)
    start = pd.Timestamp(start)
    if end is None:
        end = (ts[valid].max().floor(step) + step) if valid.any() else start + step
    end = pd.Timestamp(end)
    span = end - start
    if span <= pd.Timedelta(0) or span % step:
        raise ValueError("step must divide the window duration exactly")
    if (start - start.normalize()) % step or start.microsecond or start.nanosecond:
        raise ValueError("window start must be aligned to the step")
    marks = pd.date_range(start, end, freq=step, inclusive="left")

    low = {str(c).lower(): c for c in df.columns}
    ts_names = {n.lower() for n in ([time_col] if isinstance(time_col, str) else time_col)}
    if value_columns is None:
        value_columns = [c for c in df.columns if str(c).lower() not in ts_names]
    value_columns = [low[c.lower()] if c.lower() in low else c for c in value_columns]
    ranges = {k.lower(): v for k, v in (ranges or {}).items()}

    in_win = valid & (ts >= start) & (ts < end)
    cand = in_win & ts.isin(marks)
    raw = pd.DataFrame({c: df.loc[cand, c].astype(object).where(df.loc[cand, c].notna(), "")
                        .astype(str).str.strip() for c in value_columns})
    raw["__ts"] = ts[cand]
    groups = {t: g[value_columns].values.tolist() for t, g in raw.groupby("__ts")}

    counts = dict.fromkeys(("ok", "missing", "conflict", "invalid_value"), 0)
    dup = 0
    recs = []
    bad: list[str]
    for m in marks:
        rows = groups.get(m)
        if not rows:
            status, vals, bad = "missing", None, []
            counts["missing"] += 1
        else:
            keys = {tuple(_num(v) if _num(v) is not None else v for v in r) for r in rows}
            if len(keys) > 1:
                status, vals, bad = "conflict", None, []
                counts["conflict"] += 1
            else:
                dup += len(rows) - 1
                vals = rows[0]
                bad = [c for c, v in zip(value_columns, vals)
                       if _bad(_num(v), ranges.get(str(c).lower()))]
                status = "invalid_value" if bad else "ok"
                counts[status] += 1
        rec = {"mark": m, "status": status, "invalid_columns": ";".join(map(str, bad))}
        for j, c in enumerate(value_columns):
            v = _num(vals[j]) if vals is not None else None
            rec[c] = float("nan") if v is None else v
        recs.append(rec)
    selected = pd.DataFrame(recs, columns=["mark", "status", "invalid_columns", *value_columns])

    report = {
        "rows_read": int(len(df)),
        "rows_retained": counts["ok"],
        "expected": len(marks),
        **counts,
        "duplicates_collapsed": dup,
        "invalid_timestamp": int((~valid).sum()),
        "out_of_window": int((valid & ~in_win).sum()),
        "start": start.isoformat(), "end": end.isoformat(),
        "interval_min": interval_min,
    }
    assert report["expected"] == sum(counts.values()) == len(selected)  # contract invariant
    return selected, report


def export_csv(selected: pd.DataFrame, path) -> None:
    """Write ``selected`` as CSV (ISO marks, empty cell for absent values)."""
    out = selected.copy()
    out["mark"] = out["mark"].dt.strftime("%Y-%m-%d %H:%M:%S")
    out.to_csv(path, index=False, lineterminator="\n")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Exact-mode temporal filter for SCADA exports")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--interval", type=int, default=10, help="minutes (default 10)")
    p.add_argument("--start", help="window start, e.g. '2026-01-05 08:00:00'")
    p.add_argument("--end", help="window end (exclusive)")
    p.add_argument("--timestamp", help="timestamp column when the header has several")
    p.add_argument("--columns", help="comma-separated value columns (default: every non-timestamp column)")
    a = p.parse_args(argv)
    df, tcol = read_scada_csv(Path(a.input), a.timestamp)
    cols = [c.strip().lower() for c in a.columns.split(",")] if a.columns else None
    sel, rep = select_exact(df, tcol, a.interval, a.start, a.end, value_columns=cols)
    export_csv(sel, a.output)
    print(rep)
    return 0


if __name__ == "__main__":
    sys.exit(main())
