"""Run the JavaScript unit tests of the web analyzer's engine with Node's test runner."""

import shutil
import subprocess
from pathlib import Path

import pytest

JS_TESTS = Path(__file__).resolve().parent / "js"


def test_motor_js_unit_tests_pass() -> None:
    node = shutil.which("node")
    if node is None:
        pytest.skip("Node.js is not installed; GitHub's ubuntu-latest runner has it")
    run = subprocess.run(
        [node, "--test", *sorted(str(p) for p in JS_TESTS.glob("*.test.js"))],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert run.returncode == 0, run.stdout[-4000:] + run.stderr[-2000:]
