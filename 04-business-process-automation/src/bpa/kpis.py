"""KPI calculation per docs/kpi-dictionary.md (v0.3): KPI-01, 03, 07, 08.

Ratios aggregate as sum(numerators) / sum(denominators) (dictionary §4), never
as an average of ratios. Everything is computed with exact integers/Fractions;
rounding happens only in ``present`` (dictionary §7.5). Denominator 0 -> N/A.
"""
import datetime as dt
from dataclasses import dataclass
from fractions import Fraction

DICTIONARY_VERSION = "0.3"
CORRECTION_WINDOW_DAYS = 60  # KPI-07 observation window

# dictionary §2: contract -> resolution SLA in hours (synthetic)
SLA_HOURS = {"C-01": 8, "C-02": 12, "C-03": 24, "C-04": 6, "C-05": 24, "C-06": 12, "C-07": 8}

NA = "N/A"


@dataclass(frozen=True)
class Kpi:
    kpi: str
    scope: str                 # contract id or "PORTFOLIO"
    month: str
    numerator: int
    denominator: int
    unit: str                  # "%", "h", "business_days"
    status: str                # OK | N/A | PROVISIONAL | CONFIG_FALTANTE
    value: object = None       # Fraction (exact) or None when N/A

    def present(self):
        if self.value is None:
            return NA
        digits = 2 if self.unit == "h" else 1
        return f"{float(self.value):.{digits}f}"


def _mk(kpi, scope, month, num, den, unit, status="OK", factor=1):
    if status == "CONFIG_FALTANTE":
        return Kpi(kpi, scope, month, 0, 0, unit, status, None)
    if den == 0:
        return Kpi(kpi, scope, month, 0, 0, unit, NA, None)
    return Kpi(kpi, scope, month, num, den, unit, status, Fraction(num, den) * factor)


def business_days_between(start, end):
    """Mon-Fri days in (start, end]; synthetic holiday list is empty (§3.1)."""
    n, d = 0, start
    while d < end:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def _net_min(opened, closed, paused):
    o, c = dt.datetime.fromisoformat(opened), dt.datetime.fromisoformat(closed)
    return int((c - o).total_seconds() // 60) - paused


def _contracts(conn):
    return sorted({r[0] for r in conn.execute(
        "SELECT contract_id FROM tickets UNION SELECT contract_id FROM invoices")})


def compute(conn, month, as_of):
    """Return ``{(kpi, scope): Kpi}`` for ``month`` ("YYYY-MM") observed at ``as_of`` (date)."""
    out = {}
    contracts = _contracts(conn)
    tk = conn.execute(
        "SELECT contract_id, opened_at, closed_at, paused_min, status, priority FROM tickets "
        "WHERE substr(closed_at,1,7)=?", (month,)).fetchall()
    for c in contracts:
        if c not in SLA_HOURS:
            for k, u in (("KPI-01", "%"), ("KPI-03", "h"), ("KPI-07", "%"),
                         ("KPI-08", "business_days")):
                out[(k, c)] = _mk(k, c, month, 0, 0, u, "CONFIG_FALTANTE")
            continue
        sla = SLA_HOURS[c] * 60
        # population: closed only (cancelled and duplicate tickets excluded, KPI-01)
        nets = [(_net_min(r[1], r[2], r[3]), r[5])
                for r in tk if r[0] == c and r[4] == "closed"]
        out[("KPI-01", c)] = _mk("KPI-01", c, month, sum(1 for n, _ in nets if n <= sla),
                                 len(nets), "%", factor=100)
        mttr = [n for n, p in nets if p != "consulta" and n > 0]
        out[("KPI-03", c)] = _mk("KPI-03", c, month, sum(mttr), len(mttr), "h",
                                 factor=Fraction(1, 60))
        inv = conn.execute(
            "SELECT period_close, issued_on, corrected FROM invoices "
            "WHERE contract_id=? AND substr(issued_on,1,7)=?", (c, month)).fetchall()
        window_open = any(
            dt.date.fromisoformat(i[1]) + dt.timedelta(days=CORRECTION_WINDOW_DAYS) > as_of
            for i in inv)
        out[("KPI-07", c)] = _mk("KPI-07", c, month, sum(1 for i in inv if not i[2]), len(inv),
                                 "%", "PROVISIONAL" if window_open else "OK", 100)
        days = [business_days_between(dt.date.fromisoformat(i[0]), dt.date.fromisoformat(i[1]))
                for i in inv]
        out[("KPI-08", c)] = _mk("KPI-08", c, month, sum(days), len(days), "business_days")
    for k, u, f in (("KPI-01", "%", 100), ("KPI-03", "h", Fraction(1, 60)),
                    ("KPI-07", "%", 100), ("KPI-08", "business_days", 1)):
        parts = [out[(k, c)] for c in contracts
                 if out[(k, c)].status != "CONFIG_FALTANTE"]
        status = "PROVISIONAL" if any(p.status == "PROVISIONAL" for p in parts) else "OK"
        out[(k, "PORTFOLIO")] = _mk(k, "PORTFOLIO", month,
                                    sum(p.numerator for p in parts),
                                    sum(p.denominator for p in parts), u, status, f)
    return out
