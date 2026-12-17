"""SCADA-02: static checks of the VBA modules (Excel itself is not available in CI)."""
import re
from pathlib import Path

VBA = Path(__file__).resolve().parents[1] / "version-2018-excel-filter" / "vba"
FORBIDDEN = re.compile(
    r"^\s*(Public |Private )?Declare\b|CreateObject|GetObject|Scripting\.|ADODB|MSXML|WScript|\bShell\s*\(|ActiveX",
    re.I | re.M,
)
CODE_ONLY = re.compile(r"'.*$", re.M)  # strip comments


def test_modules_present():
    names = {p.name for p in VBA.glob("*.bas")}
    assert {"ScadaParse.bas", "ScadaIO.bas", "ScadaFilter.bas", "ScadaMain.bas", "ScadaSelfTest.bas"} <= names


def test_option_explicit_and_module_name():
    for p in VBA.glob("*.bas"):
        text = p.read_text(encoding="utf-8")
        assert f'Attribute VB_Name = "{p.stem}"' in text, p.name
        assert "Option Explicit" in text, p.name


def test_no_activex_or_windows_api():
    for p in VBA.glob("*.bas"):
        code = CODE_ONLY.sub("", p.read_text(encoding="utf-8"))
        assert not FORBIDDEN.search(code), p.name


def test_settings_restored_and_new_sheet():
    main = (VBA / "ScadaMain.bas").read_text(encoding="utf-8")
    assert "RestoreAppState" in main and "On Error GoTo Fail" in main
    assert "Worksheets.Add" in main and "UniqueSheetName" in main
