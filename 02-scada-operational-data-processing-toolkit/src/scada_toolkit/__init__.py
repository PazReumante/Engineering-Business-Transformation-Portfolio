"""SCADA operational data processing toolkit (synthetic data only)."""
from .generator import VARIABLES, generate, injection_manifest

__all__ = ["VARIABLES", "generate", "injection_manifest"]
