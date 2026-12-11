"""Deterministic 100 % synthetic source files for the 7 fictitious contracts.

Rendering each canonical row through its contract's SourceSpec yields seven
different schemas (CSV and XLSX). Nothing here derives from real data. XLSX
files are generated at run time and never committed (repo policy).
"""
import csv
import datetime as dt
from decimal import Decimal

from .etl import DATE_FORMATS, EXCEL_EPOCH, LOCAL_OFFSET
from .migration import ALL_SPECS
from .kpis import SLA_HOURS
from .xlsx import write_xlsx

D = dt.datetime


def canonical_tickets(cid):
    """Rows: (ticket_id, opened, closed, paused_min, status, priority).

    n = contract index (1..7) gives each contract a different size.
    """
    n = int(cid[-2:])
    s = SLA_HOURS[cid]
    o = D(2026, 3, 2, 8, 0)
    rows = [
        ("T1", o, o + dt.timedelta(minutes=60 * s - 60), 0, "closed", "normal"),      # in SLA
        ("T2", o, o + dt.timedelta(minutes=60 * s + 60), 0, "closed", "normal"),      # over SLA
        ("T3", o, o + dt.timedelta(minutes=60 * (s + 2)), 180, "closed", "consulta"),  # net s-1 h
        ("T4", o, o + dt.timedelta(hours=1), 0, "cancelled", "normal"),
        ("T5", o, o + dt.timedelta(hours=1), 0, "duplicate", "normal"),
        ("T1", o, o + dt.timedelta(minutes=60 * s - 60), 0, "closed", "normal"),      # exact dup
        ("T7", o, o - dt.timedelta(hours=1), 0, "closed", "normal"),                  # reject
        ("T8", D(2026, 4, 2, 8, 0), D(2026, 4, 2, 10, 0), 0, "closed", "normal"),     # April
    ]
    rows += [(f"X{i}", o, o + dt.timedelta(hours=2), 0, "closed", "normal") for i in range(n)]
    if n == 3:   # same key, different content -> KEY_CONFLICT (both copies rejected)
        rows += [("K1", o, o + dt.timedelta(hours=2), 0, "closed", "normal"),
                 ("K1", o, o + dt.timedelta(hours=3), 0, "closed", "normal")]
    return rows


def canonical_invoices(cid):
    """Rows: (invoice_id, period_close, issued_on, amount, corrected); amount in euros."""
    n = int(cid[-2:])
    close = dt.date(2026, 2, 28)
    base = Decimal(1000 + 100 * n)
    return [
        ("F1", close, dt.date(2026, 3, 4), base, False),
        ("F2", close, dt.date(2026, 3, 10), Decimal("1250.50"), True),
        ("F3", close, dt.date(2026, 3, 12), Decimal("99.99"), n % 2 == 0),
        ("F1", close, dt.date(2026, 3, 4), base, False),                    # exact duplicate
        ("F5", close, dt.date(2026, 3, 5), Decimal("10.005"), False),       # 3 decimals: reject
        ("F6", close, dt.date(2026, 2, 27), Decimal("5.00"), False),        # before close: reject
    ]


def _enc_dt(spec, value):
    f = spec.date_format
    if f == "epoch":
        return str(int((value - LOCAL_OFFSET - D(1970, 1, 1)).total_seconds()))
    if f == "excel_serial":
        secs = int((value - EXCEL_EPOCH).total_seconds())
        return Decimal(secs) / Decimal(86400)
    return value.strftime(DATE_FORMATS[f])


def _enc_date(spec, value):
    return _enc_dt(spec, D(value.year, value.month, value.day))


def _enc_number(spec, value):
    text = format(value, "f")
    if spec.decimal == ",":
        whole, _, frac = text.partition(".")
        groups = []
        while len(whole) > 3:
            groups.insert(0, whole[-3:])
            whole = whole[:-3]
        groups.insert(0, whole)
        text = ".".join(groups) + ("," + frac if frac else "")
    return text


def _cell(spec, text):
    """XLSX: numeric when the text is a plain '.'-decimal number, else text."""
    if spec.fmt == "xlsx" and spec.decimal == "." and isinstance(text, str):
        try:
            Decimal(text)
            return Decimal(text)
        except Exception:
            return text
    return text


def render(spec):
    c = spec.columns
    if spec.entity == "ticket":
        header = [c[k] for k in ("ticket_id", "opened_at", "closed_at", "paused", "status")]
        if "priority" in c:
            header.append(c["priority"])
        inv_status = {v: k for k, v in spec.status_map.items()}
        inv_prio = {v: k for k, v in spec.priority_map.items()}
        rows = []
        for tid, op, cl, pause, st, pr in canonical_tickets(spec.contract_id):
            p = Decimal(pause) / (60 if spec.pause_unit == "hours" else 1)
            p = p.quantize(Decimal(1)) if p == p.to_integral_value() else p
            row = [tid, _enc_dt(spec, op), _enc_dt(spec, cl), _enc_number(spec, p),
                   inv_status[st]]
            if "priority" in c:
                row.append(inv_prio[pr])
            rows.append(row)
    else:
        header = [c[k] for k in ("invoice_id", "period_close", "issued_on", "amount", "corrected")]
        rows = []
        for iid, close, issued, amount, corr in canonical_invoices(spec.contract_id):
            rows.append([iid, _enc_date(spec, close), _enc_date(spec, issued),
                         _enc_number(spec, amount), "S" if corr else "N"])
    return header, rows


def write_sources(directory, specs=ALL_SPECS):
    for spec in specs:
        header, rows = render(spec)
        path = f"{directory}/{spec.filename}"
        if spec.fmt == "csv":
            with open(path, "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh, delimiter=spec.delimiter)
                w.writerow(header)
                w.writerows(rows)
        else:
            body = [[_cell(spec, v) if not isinstance(v, Decimal) else v for v in r] for r in rows]
            write_xlsx(path, spec.sheet, [header] + body)


if __name__ == "__main__":
    import sys
    write_sources(sys.argv[1])
