import math
import sys
from decimal import Decimal as D
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from deg_feasibility import (  # noqa: E402
    REFERENCE_PARAMS, THESIS_CASH_FLOW, THESIS_FIRST_YEAR, ValidationError, first_year, npv, sensitivity, unit_costs,
)


def test_reference_case_within_method_tolerances():
    c = unit_costs()
    assert abs(c["drilling"] - D("531.19")) <= D("0.5")
    assert abs(c["blasting"] - D("529.08")) <= D("0.5")
    assert abs(c["loading"] - D("427.73")) <= D("0.25")
    assert c["transport"] == D("7000")
    assert abs(c["total"] - D("8488.00")) <= D("0.5")
    assert abs(c["total"] - D("8487.73")) <= D("0.5")  # published sum, see method.md 4


def test_tonnage_per_mesh():
    assert abs(unit_costs()["tonnage_per_mesh_t"] - D("23.2031")) < D("0.0001")


def test_units_consistency_doubling_diesel_price():
    base = unit_costs()
    p = dict(REFERENCE_PARAMS, diesel_clp_l=1072)
    c = unit_costs(p)
    assert c["drilling"] == pytest.approx(base["drilling"] * 2)
    assert c["loading"] == pytest.approx(base["loading"] * 2)
    assert c["blasting"] == base["blasting"]


def test_thesis_cash_flow_reproduces_table_6_12_2():
    res = first_year(**THESIS_CASH_FLOW)
    assert res["profit_before_tax_clp"] == D(79016056)
    assert res["tax_clp"].quantize(D(1)) == D(5531124)
    assert res["net_profit_clp"].quantize(D(1)) == D(73484932)
    assert res["npv_clp"].quantize(D(1)) == D(37067071)
    assert (res["irr"] * 100).quantize(D(1)) == D(174)


def test_recomputed_inputs_and_sales_sensitivity():
    y = THESIS_FIRST_YEAR
    assert y["sales_clp"] == D(187719348)
    assert y["variable_costs_clp"] == D(32254400)
    assert first_year(**y)["npv_clp"].quantize(D(1)) == D(37066159)
    low = first_year(**dict(y, sales_clp=y["sales_clp"] * D("0.8")))
    assert low["npv_clp"].quantize(D(1)) == D(6704595)
    lower = first_year(**dict(y, sales_clp=y["sales_clp"] * D("0.7")))
    assert lower["npv_clp"] < 0


@pytest.mark.parametrize("args", [(-1, 0, 0, 1, 0.07, 0.15), (1, -1, 0, 1, 0.07, 0.15),
                                  (1, 0, -1, 1, 0.07, 0.15), (1, 0, 0, 0, 0.07, 0.15),
                                  (1, 0, 0, 1, 1, 0.15), (1, 0, 0, 1, -0.1, 0.15),
                                  (1, 0, 0, 1, 0.07, -1), (1, 0, 0, 1, 0.07, 11),
                                  ("x", 0, 0, 1, 0.07, 0.15)])
def test_first_year_rejects_invalid(args):
    with pytest.raises(ValidationError):
        first_year(*args)


def test_npv_zero_rate_is_sum():
    assert npv([-10, 5, 5], 0) == D(0)


@pytest.mark.parametrize("cf,rate", [([], 0.1), ("abc", 0.1), ([1, None], 0.1),
                                      ([1, float("nan")], 0.1), ([True], 0.1),
                                      ([1], -1), ([1], float("inf")), ([1], "x")])
def test_npv_rejects_invalid(cf, rate):
    with pytest.raises(ValidationError):
        npv(cf, rate)


@pytest.mark.parametrize("key,val", [("density_t_m3", 0), ("diesel_clp_l", -5),
                                      ("tunnel_factor", 1.5), ("n_drill_holes", 2.5),
                                      ("advance_m", math.nan), ("anfo_clp_kg", "abc"),
                                      ("transport_clp_t", True), ("mesh_width_m", None)])
def test_unit_costs_rejects_bad_values(key, val):
    with pytest.raises(ValidationError):
        unit_costs(dict(REFERENCE_PARAMS, **{key: val}))


def test_unit_costs_rejects_missing_and_unknown():
    p = dict(REFERENCE_PARAMS)
    del p["density_t_m3"]
    with pytest.raises(ValidationError):
        unit_costs(p)
    with pytest.raises(ValidationError):
        unit_costs(dict(REFERENCE_PARAMS, extra=1))
    with pytest.raises(ValidationError):
        unit_costs([1, 2])


def test_sensitivity_monotonic_and_validated():
    res = sensitivity(None, "transport_clp_t", [6000, 7000, 8000])
    assert [r["total"] for r in res] == sorted(r["total"] for r in res)
    assert res[1]["delta_vs_base"] == 0
    assert res[2]["delta_vs_base"] == D(1000)
    with pytest.raises(ValidationError):
        sensitivity(None, "nope", [1])
    with pytest.raises(ValidationError):
        sensitivity(None, "transport_clp_t", [])
    with pytest.raises(ValidationError):
        sensitivity(None, "transport_clp_t", [-1])
