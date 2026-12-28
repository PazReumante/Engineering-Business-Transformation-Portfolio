"""Unit-cost and NPV engine for the small-scale mining feasibility method.

Formulas follow docs/method.md (sections 2 and 3.1). Money is CLP, mass is
tonnes, lengths are given in the unit named by each parameter suffix. All
arithmetic uses Decimal; inputs are validated (type, finiteness, range).
No external dependencies.
"""
from __future__ import annotations

from decimal import Decimal, getcontext
from numbers import Real
from typing import Any, Iterable, Mapping

getcontext().prec = 28

__all__ = ["REFERENCE_PARAMS", "ValidationError", "unit_costs", "npv", "sensitivity",
           "first_year", "THESIS_CASH_FLOW", "THESIS_FIRST_YEAR"]


class ValidationError(ValueError):
    """Raised for missing, unknown, mistyped or out-of-range inputs."""


# name: (reference value, min inclusive, max inclusive, unit). Ranges are
# plausibility bounds for this method, not claims about any real site.
_SPEC: dict[str, tuple[str, str, str, str]] = {
    "mesh_length_m": ("2.5", "0.5", "10", "m"),
    "mesh_width_m": ("2.5", "0.5", "10", "m"),
    "advance_m": ("1.5", "0.3", "5", "m"),
    "density_t_m3": ("2.7", "1.5", "5", "t/m3"),
    "tunnel_factor": ("0.9166666666666666666666666667", "0.5", "1", "-"),  # 11/12
    "n_drill_holes": ("27", "1", "200", "count"),
    "hole_length_mm": ("1500", "300", "6000", "mm"),
    "drill_speed_mm_min": ("300", "50", "2000", "mm/min"),
    "compressor_l_h": ("10.22", "0.1", "200", "l/h"),
    "diesel_clp_l": ("536", "1", "10000", "CLP/l"),
    "n_blast_holes": ("23", "1", "200", "count"),
    "anfo_kg_per_hole": ("1.25", "0.05", "20", "kg/hole"),
    "anfo_clp_kg": ("427", "1", "10000", "CLP/kg"),
    "loader_distance_km": ("0.07", "0.005", "1", "km"),
    "loader_speed_out_km_h": ("12.5", "1", "40", "km/h"),
    "loader_speed_back_km_h": ("10.5", "1", "40", "km/h"),
    "loader_manoeuvre_s": ("50", "0", "600", "s"),
    "loader_bucket_t": ("0.9755555555555555555555555556", "0.05", "10", "t"),
    "bucket_fill_factor": ("0.9", "0.1", "1", "-"),
    "n_loader_cycles": ("25", "1", "200", "count"),
    "truck_capacity_t": ("20", "1", "100", "t"),
    "truck_pass_s": ("22.5", "1", "300", "s"),
    "loader_l_h": ("11.01", "0.1", "200", "l/h"),
    "transport_clp_t": ("7000", "0", "100000", "CLP/t"),
}

REFERENCE_PARAMS: dict[str, Decimal] = {k: Decimal(v[0]) for k, v in _SPEC.items()}
# Bucket nominal capacity 0.878 t / 0.9 usable (method.md 2.4) -> exact stored above.


def _to_decimal(name: str, value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (Real, Decimal, str)):
        raise ValidationError(f"{name}: expected a number, got {type(value).__name__}")
    try:
        d = Decimal(str(value)) if not isinstance(value, Decimal) else value
    except Exception as exc:  # decimal.InvalidOperation
        raise ValidationError(f"{name}: not a number: {value!r}") from exc
    if not d.is_finite():
        raise ValidationError(f"{name}: must be finite, got {value!r}")
    return d


def _validate(params: Mapping[str, Any]) -> dict[str, Decimal]:
    if not isinstance(params, Mapping):
        raise ValidationError("params must be a mapping")
    unknown = set(params) - set(_SPEC)
    if unknown:
        raise ValidationError(f"unknown parameters: {sorted(unknown)}")
    missing = set(_SPEC) - set(params)
    if missing:
        raise ValidationError(f"missing parameters: {sorted(missing)}")
    out: dict[str, Decimal] = {}
    for name, (_, lo, hi, unit) in _SPEC.items():
        d = _to_decimal(name, params[name])
        if not (Decimal(lo) <= d <= Decimal(hi)):
            raise ValidationError(f"{name}: {d} outside [{lo}, {hi}] {unit}")
        out[name] = d
    if out["n_blast_holes"] != out["n_blast_holes"].to_integral_value():
        raise ValidationError("n_blast_holes must be an integer")
    for k in ("n_drill_holes", "n_loader_cycles"):
        if out[k] != out[k].to_integral_value():
            raise ValidationError(f"{k} must be an integer")
    return out


def unit_costs(params: Mapping[str, Any] | None = None) -> dict[str, Decimal]:
    """Unit costs in CLP/t per operation plus total (method.md section 2).

    ``params=None`` uses REFERENCE_PARAMS. Returns unrounded Decimals under
    keys: tonnage_per_mesh_t, drilling, blasting, loading, transport, total.
    """
    p = _validate(REFERENCE_PARAMS if params is None else params)
    t_mesh = (p["mesh_length_m"] * p["mesh_width_m"] * p["advance_m"]
              * p["density_t_m3"] * p["tunnel_factor"])

    # 2.2 drilling
    hole_min = p["hole_length_mm"] / p["drill_speed_mm_min"]
    hours = p["n_drill_holes"] * hole_min / 60
    drilling = hours * p["compressor_l_h"] * p["diesel_clp_l"] / t_mesh

    # 2.3 blasting
    blasting = p["n_blast_holes"] * p["anfo_kg_per_hole"] * p["anfo_clp_kg"] / t_mesh

    # 2.4 loading and haulage
    cycle_s = (p["loader_distance_km"] / p["loader_speed_out_km_h"] * 3600
               + p["loader_distance_km"] / p["loader_speed_back_km_h"] * 3600
               + p["loader_manoeuvre_s"])
    haul_min = p["n_loader_cycles"] * cycle_s / 60
    useful_bucket = p["loader_bucket_t"] * p["bucket_fill_factor"]
    load_min = p["truck_capacity_t"] / useful_bucket * p["truck_pass_s"] / 60
    t_cycle_h = (2 * haul_min + load_min) / 60
    loading = t_cycle_h * p["loader_l_h"] * p["diesel_clp_l"] / p["truck_capacity_t"]

    transport = p["transport_clp_t"]
    return {
        "tonnage_per_mesh_t": t_mesh,
        "drilling": drilling,
        "blasting": blasting,
        "loading": loading,
        "transport": transport,
        "total": drilling + blasting + loading + transport,
    }


def npv(cashflows: Iterable[Any], rate: Any) -> Decimal:
    """Net present value: sum(CF_t / (1+rate)^t), CF_0 at t=0 (method.md 3.1).

    ``rate`` is a fraction per period (0.10 = 10 %), must be finite and > -1.
    """
    if isinstance(cashflows, (str, bytes, Mapping)):
        raise ValidationError("cashflows must be a sequence of numbers")
    flows = [_to_decimal(f"cashflows[{i}]", v) for i, v in enumerate(cashflows)]
    if not flows:
        raise ValidationError("cashflows must not be empty")
    r = _to_decimal("rate", rate)
    if r <= Decimal(-1) or r > Decimal(10):
        raise ValidationError(f"rate {r} outside (-1, 10]")
    base = 1 + r
    return sum((cf / base ** t for t, cf in enumerate(flows)), Decimal(0))


def sensitivity(params: Mapping[str, Any] | None, var: str,
                values: Iterable[Any]) -> list[dict[str, Decimal]]:
    """Re-run unit_costs varying one parameter.

    Returns ``[{"value": v, "total": CLP/t, "delta_vs_base": total - base}]``
    in the order of ``values``. Every value is validated like any input.
    """
    base_params = dict(REFERENCE_PARAMS if params is None else params)
    if var not in _SPEC:
        raise ValidationError(f"unknown variable: {var!r}")
    vals = list(values)
    if not vals:
        raise ValidationError("values must not be empty")
    base_total = unit_costs(base_params)["total"]
    out = []
    for v in vals:
        total = unit_costs({**base_params, var: v})["total"]
        out.append({"value": _to_decimal(var, v), "total": total,
                    "delta_vs_base": total - base_total})
    return out



# Cash flow of the thesis, Table 6.12.2, as written (CLP, first year).
THESIS_CASH_FLOW: dict[str, Decimal] = {
    "sales_clp": Decimal(187719336),
    "variable_costs_clp": Decimal(32253260),
    "fixed_costs_clp": Decimal(76450020),
    "investment_clp": Decimal(26832870),
    "tax_rate": Decimal("0.07"),
    "rate": Decimal("0.15"),
}

# Same inputs with sales and variable costs recomputed from their products:
# 3,420 t x 53,819 CLP/t + 24 t x 152,432 CLP/t, and 3,800 t x 8,488 CLP/t
# (method.md 5, D5 and D6).
THESIS_FIRST_YEAR: dict[str, Decimal] = {
    **THESIS_CASH_FLOW,
    "sales_clp": Decimal(3420) * 53819 + Decimal(24) * 152432,
    "variable_costs_clp": Decimal(3800) * 8488,
}


def first_year(sales_clp: Any, variable_costs_clp: Any, fixed_costs_clp: Any,
               investment_clp: Any, tax_rate: Any, rate: Any) -> dict[str, Decimal]:
    """One-year cash flow, NPV and IRR as in the thesis (method.md 3.1).

    Profit before tax = sales - variable costs - fixed costs; tax applies to
    that profit; NPV = -investment + net profit / (1 + rate); with one
    period, IRR = net profit / investment - 1. Money in CLP, rates as
    fractions.
    """
    s = _to_decimal("sales_clp", sales_clp)
    v = _to_decimal("variable_costs_clp", variable_costs_clp)
    f = _to_decimal("fixed_costs_clp", fixed_costs_clp)
    i0 = _to_decimal("investment_clp", investment_clp)
    t = _to_decimal("tax_rate", tax_rate)
    r = _to_decimal("rate", rate)
    if min(s, v, f) < 0:
        raise ValidationError("sales and costs must be >= 0")
    if i0 <= 0:
        raise ValidationError("investment_clp must be > 0")
    if not Decimal(0) <= t < Decimal(1):
        raise ValidationError(f"tax_rate {t} outside [0, 1)")
    if r <= Decimal(-1) or r > Decimal(10):
        raise ValidationError(f"rate {r} outside (-1, 10]")
    before_tax = s - v - f
    tax = before_tax * t
    net = before_tax - tax
    return {"profit_before_tax_clp": before_tax, "tax_clp": tax, "net_profit_clp": net,
            "npv_clp": npv([-i0, net], r), "irr": net / i0 - 1}
