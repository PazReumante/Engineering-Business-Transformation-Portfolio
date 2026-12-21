"""Shared fixtures: the public log is read once per test session."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from opcontrol.log import load_cases  # noqa: E402


@pytest.fixture(scope="session")
def cases():
    return load_cases()
