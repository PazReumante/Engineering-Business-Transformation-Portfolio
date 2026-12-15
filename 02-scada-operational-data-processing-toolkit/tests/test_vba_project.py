"""SCADA-02: the generated VBA project and the panel workbook.

Excel is not available in CI, so these tests check the file structure with independent
readers: ``olefile`` for the compound file and our own decompressor, which follows
[MS-OVBA] 2.4.1, for every module stream.
"""
import io
import sys
import zipfile
from pathlib import Path

import olefile
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from scada_toolkit import vba_project as V  # noqa: E402

COMMITTED = ROOT / "version-2018-excel-filter" / "scada-reconstructed-workbook.xlsm"


@pytest.mark.parametrize("size", [0, 1, 3, 100, 4095, 4096, 4097, 20000])
def test_compress_round_trip(size):
    data = bytes((i * 7 + i // 13) % 251 for i in range(size)) + b"abcabcabc" * (size // 50)
    assert V.decompress(V.compress(data)) == data


def test_compress_round_trip_on_real_module():
    src = (ROOT / "version-2018-excel-filter" / "vba" / "ScadaMain.bas").read_bytes()
    assert V.decompress(V.compress(src)) == src


def test_decompress_rejects_other_data():
    with pytest.raises(ValueError):
        V.decompress(b"")
    with pytest.raises(ValueError):
        V.decompress(b"\x00abc")


@pytest.mark.parametrize("data", [b"", b"\x00\x00\x00\x00", b"\xff" * 29])
@pytest.mark.parametrize("seed", [0, 0x5A, 0xFF])
def test_project_encryption_round_trip(data, seed):
    assert V._decrypt(V._encrypt(data, V.PROJECT_ID, seed)) == data


def _streams(blob):
    ole = olefile.OleFileIO(io.BytesIO(blob))
    return ole, {"/".join(p): p for p in ole.listdir()}


def test_build_is_readable_by_olefile_and_keeps_sources():
    mods = V.panel_modules()
    ole, names = _streams(V.build(mods))
    for want in ("PROJECT", "PROJECTwm", "VBA/dir", "VBA/_VBA_PROJECT"):
        assert want in names
    for m in mods:
        got = V.decompress(ole.openstream(names["VBA/" + m["name"]]).read()).decode("cp1252")
        assert got == m["source"].replace("\r\n", "\n").replace("\n", "\r\n")
    project = ole.openstream(names["PROJECT"]).read().decode("cp1252")
    assert "Module=ScadaPanel" in project and "Document=Sheet1/&H00000000" in project


def test_panel_modules_are_the_nine_expected():
    names = [m["name"] for m in V.panel_modules()]
    assert names == ["ThisWorkbook", "Sheet1", *V.STANDARD_MODULES]


def test_build_is_deterministic():
    assert V.build(V.panel_modules()) == V.build(V.panel_modules())


def test_panel_workbook(tmp_path):
    out = V.build_panel_workbook(tmp_path / "panel.xlsm")
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        assert "xl/vbaProject.bin" in names
        assert z.read("xl/vbaProject.bin") == V.build(V.panel_modules())
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
        drawing = "".join(z.read(n).decode() for n in names if n.startswith("xl/drawings/vmlDrawing"))
    assert "PanelLoadFile" in drawing and "PanelAccept" in drawing
    assert "dataValidation" in sheet


def test_committed_workbook_matches_the_sources():
    """The committed .xlsm must be rebuilt (``python -m scada_toolkit.vba_project``) after any .bas change."""
    with zipfile.ZipFile(COMMITTED) as z:
        assert z.read("xl/vbaProject.bin") == V.build(V.panel_modules())


def test_main_writes_the_workbook(tmp_path, capsys):
    assert V.main([str(tmp_path / "x.xlsm")]) == 0
    assert (tmp_path / "x.xlsm").exists()
    assert "x.xlsm" in capsys.readouterr().out
