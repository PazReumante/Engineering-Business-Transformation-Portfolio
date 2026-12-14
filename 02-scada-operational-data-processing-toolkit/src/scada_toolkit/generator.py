"""Synthetic SCADA data generator for a generic seawater/brackish reverse-osmosis plant.

100 % synthetic: every value is produced from scratch by a seeded NumPy
generator. No real plant, company or person is represented.

``generate(start, hours, seed, variables)`` returns a DataFrame sampled at
1 Hz with a ``timestamp`` column, the requested process variables and an
``injected`` column that marks every injected edge case (empty string = clean).

Edge cases (when ``inject=True``) -- the row count is preserved because the
number of removed rows equals the number of inserted duplicates:

* ``midnight``            row at 00:00:00 (day rollover inside the window)
* ``gap_before:<n>``      row that follows ``n`` missing rows (rows removed)
* ``duplicate``           exact copy of the previous row (same timestamp)
* ``invalid_sentinel``    value replaced by -9999 (typical PLC error code)
* ``invalid_out_of_range``value far outside the physical range
* ``invalid_nan``         value replaced by NaN (sensor dropout)
Several tags on one row are joined with ``;``.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

__all__ = ["VARIABLES", "generate", "injection_manifest", "SPECS"]


@dataclass(frozen=True)
class VarSpec:
    name: str
    unit: str
    description: str
    nominal: float
    lo: float  # plausible physical minimum
    hi: float  # plausible physical maximum


SPECS: dict[str, VarSpec] = {
    s.name: s
    for s in [
        VarSpec("feed_flow_m3h", "m3/h", "Feed water flow to the RO train", 120.0, 0.0, 200.0),
        VarSpec("permeate_flow_m3h", "m3/h", "Product (permeate) flow", 84.0, 0.0, 150.0),
        VarSpec("concentrate_flow_m3h", "m3/h", "Reject (concentrate) flow", 36.0, 0.0, 100.0),
        VarSpec("feed_pressure_bar", "bar", "Pressure at membrane inlet", 14.0, 0.0, 25.0),
        VarSpec("concentrate_pressure_bar", "bar", "Pressure at membrane outlet", 12.6, 0.0, 25.0),
        VarSpec("dp_membrane_bar", "bar", "Differential pressure across the membrane stage", 1.4, 0.0, 5.0),
        VarSpec("feed_conductivity_uscm", "uS/cm", "Feed water conductivity", 1500.0, 200.0, 5000.0),
        VarSpec("permeate_conductivity_uscm", "uS/cm", "Permeate conductivity", 35.0, 1.0, 300.0),
        VarSpec("feed_temperature_c", "degC", "Feed water temperature", 18.0, 5.0, 35.0),
        VarSpec("feed_ph", "pH", "Feed water pH", 7.4, 5.5, 9.0),
        VarSpec("permeate_tank_level_pct", "%", "Permeate storage tank level", 60.0, 0.0, 100.0),
        VarSpec("hp_pump_current_a", "A", "High-pressure pump motor current", 95.0, 0.0, 160.0),
        VarSpec("recovery_pct", "%", "Recovery = permeate / feed flow x 100", 70.0, 0.0, 100.0),
    ]
}
VARIABLES: list[str] = list(SPECS)

SENTINEL = -9999.0
_OUT_OF_RANGE_FACTOR = 5.0


def _ar1(rng: np.random.Generator, n: int, phi: float, sigma: float) -> np.ndarray:
    """Zero-mean AR(1) noise with stationary std ``sigma``."""
    e = rng.normal(0.0, sigma * np.sqrt(1 - phi**2), n)
    out = np.empty(n)
    out[0] = rng.normal(0.0, sigma)
    for i in range(1, n):
        out[i] = phi * out[i - 1] + e[i]
    return out


def _clean(start: pd.Timestamp, n: int, rng: np.random.Generator) -> pd.DataFrame:
    ts = pd.date_range(start, periods=n, freq="s")
    sod = (ts.hour * 3600 + ts.minute * 60 + ts.second).to_numpy() / 86400.0  # day fraction
    day = np.sin(2 * np.pi * (sod - 0.25))  # peak ~12:00
    t = np.arange(n) / 86400.0

    # Operating load: setpoint steps every ~3 h plus a small demand cycle.
    steps = rng.uniform(0.94, 1.06, n // 10800 + 2)
    load = np.repeat(steps, 10800)[:n] + 0.02 * np.sin(2 * np.pi * sod * 2)
    temp = 18.0 + 3.0 * day + _ar1(rng, n, 0.9995, 0.15)
    fouling = 1.0 + 0.04 * t  # slow membrane fouling

    feed = 120.0 * load + _ar1(rng, n, 0.98, 0.8)
    recovery = 70.0 - 0.8 * (fouling - 1) * 25 + _ar1(rng, n, 0.999, 0.25)
    perm = feed * recovery / 100.0 + _ar1(rng, n, 0.95, 0.25)
    conc = feed - perm + _ar1(rng, n, 0.95, 0.2)
    dp = 1.4 * fouling * (feed / 120.0) ** 1.5 + _ar1(rng, n, 0.99, 0.02)
    # osmotic pressure rises with salinity, falls with temperature
    feed_cond = 1500.0 + 60.0 * np.sin(2 * np.pi * (t * 3 + 0.2)) + _ar1(rng, n, 0.9995, 15.0)
    fp = 14.0 * (feed_cond / 1500.0) ** 0.3 * (1 - 0.01 * (temp - 18)) * fouling**0.5 + _ar1(rng, n, 0.97, 0.05)
    cp = fp - dp
    perm_cond = 35.0 * (feed_cond / 1500.0) * (1 + 0.025 * (temp - 18)) * (1 + 0.08 * (fouling - 1) * 10) \
        + _ar1(rng, n, 0.99, 0.6)
    ph = 7.4 + 0.05 * day + _ar1(rng, n, 0.999, 0.03)
    level = 60.0 + 22.0 * np.sin(2 * np.pi * (sod * 3)) + _ar1(rng, n, 0.9995, 1.0)
    current = 95.0 * load * (fp / 14.0) + _ar1(rng, n, 0.9, 0.5)

    df = pd.DataFrame(
        {
            "timestamp": ts,
            "feed_flow_m3h": feed,
            "permeate_flow_m3h": perm,
            "concentrate_flow_m3h": conc,
            "feed_pressure_bar": fp,
            "concentrate_pressure_bar": cp,
            "dp_membrane_bar": dp,
            "feed_conductivity_uscm": feed_cond,
            "permeate_conductivity_uscm": perm_cond,
            "feed_temperature_c": temp,
            "feed_ph": ph,
            "permeate_tank_level_pct": level,
            "hp_pump_current_a": current,
            "recovery_pct": perm / feed * 100.0,
        }
    )
    for name, spec in SPECS.items():
        df[name] = df[name].clip(spec.lo, spec.hi).round(3)
    return df


def _inject(df: pd.DataFrame, rng: np.random.Generator, cols: list[str], n_gaps: int,
            gap_max: int, n_invalid: int) -> pd.DataFrame:
    n = len(df)
    tags: list[list[str]] = [[] for _ in range(n)]
    ts = df["timestamp"]
    for i in np.flatnonzero((ts.dt.hour == 0) & (ts.dt.minute == 0) & (ts.dt.second == 0)).tolist():
        tags[i].append("midnight")

    df = df.copy()
    # invalid values (on rows that are not removed later: choose from interior)
    inv_rows = rng.choice(np.arange(100, n - 100), size=n_invalid, replace=False)
    kinds = ["invalid_sentinel", "invalid_out_of_range", "invalid_nan"]
    for k, r in enumerate(sorted(inv_rows)):
        kind = kinds[k % 3]
        col = cols[int(rng.integers(len(cols)))]
        if kind == "invalid_sentinel":
            df.iloc[r, df.columns.get_loc(col)] = SENTINEL
        elif kind == "invalid_nan":
            df.iloc[r, df.columns.get_loc(col)] = np.nan
        else:
            df.iloc[r, df.columns.get_loc(col)] = round(SPECS[col].hi * _OUT_OF_RANGE_FACTOR, 3)
        tags[r].append(kind)

    # missing rows: gaps placed away from invalid rows and the midnight row
    protected = set(inv_rows.tolist()) | {i for i, t in enumerate(tags) if "midnight" in t}
    removed: list[int] = []
    gap_starts: list[tuple[int, int]] = []
    attempts = 0
    while len(gap_starts) < n_gaps and attempts < 1000:
        attempts += 1
        s = int(rng.integers(200, n - 200))
        ln = int(rng.integers(1, gap_max + 1))
        span = range(s - 2, s + ln + 2)
        if any(x in protected for x in span) or any(abs(s - g) < 500 for g, _ in gap_starts):
            continue
        gap_starts.append((s, ln))
        removed.extend(range(s, s + ln))
    for s, ln in gap_starts:
        tags[s + ln].append(f"gap_before:{ln}")

    # duplicates: as many as removed rows, so total row count is preserved
    dup_pool = [i for i in range(100, n - 100) if i not in set(removed) and not tags[i]]
    dup_rows = sorted(rng.choice(dup_pool, size=len(removed), replace=False).tolist())

    df["injected"] = [";".join(t) for t in tags]
    rows = []
    dup_set = set(dup_rows)
    removed_set = set(removed)
    for i in range(n):
        if i in removed_set:
            continue
        rows.append(i)
        if i in dup_set:
            rows.append(i)
    out = df.iloc[rows].reset_index(drop=True)
    first = ~out.index.to_series().isin(
        [j for j in range(1, len(rows)) if rows[j] == rows[j - 1]]
    ).to_numpy()
    out.loc[~first, "injected"] = "duplicate"
    return out


def generate(start="2026-03-14 12:00:00", hours: float = 24, seed: int = 42,
             variables: list[str] | None = None, inject: bool = True,
             n_gaps: int = 3, gap_max: int = 30, n_invalid: int = 12) -> pd.DataFrame:
    """Generate ``hours`` of 1 Hz synthetic RO-plant data.

    Same arguments -> identical output. ``variables`` selects columns
    (default: all, see ``VARIABLES``). The default start puts a midnight
    crossing in the middle of a 24 h window.
    """
    if variables is None:
        variables = list(VARIABLES)
    unknown = [v for v in variables if v not in SPECS]
    if unknown:
        raise ValueError(f"unknown variables: {unknown}; valid: {VARIABLES}")
    if not variables:
        raise ValueError("variables must not be empty")
    n = int(round(hours * 3600))
    if n < 1:
        raise ValueError("hours must give at least one sample")
    rng = np.random.default_rng(seed)
    df = _clean(pd.Timestamp(start), n, rng)[["timestamp", *variables]]
    if inject and n >= 1000:
        df = _inject(df, rng, list(variables), n_gaps, gap_max, n_invalid)
    else:
        df["injected"] = ""
    return df


def injection_manifest(df: pd.DataFrame) -> pd.DataFrame:
    """Rows of ``df`` that carry an injected edge case (index, timestamp, tag)."""
    m = df[df["injected"] != ""][["timestamp", "injected"]].copy()
    m.insert(0, "row", m.index)
    return m.reset_index(drop=True)
