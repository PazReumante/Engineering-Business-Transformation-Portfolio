"""Synthetic-parameter feasibility engine (DEG-03). See docs/method.md."""
from .model import (
    REFERENCE_PARAMS,
    ValidationError,
    npv,
    sensitivity,
    unit_costs,
)

__all__ = ["REFERENCE_PARAMS", "ValidationError", "npv", "sensitivity", "unit_costs"]
