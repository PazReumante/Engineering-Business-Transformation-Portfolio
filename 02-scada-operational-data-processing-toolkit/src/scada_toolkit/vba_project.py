"""SCADA-02: build an Excel VBA project (``vbaProject.bin``) from plain VBA source, without Excel.

Only compressed source code is stored (no compiled p-code): ``_VBA_PROJECT`` carries version
0xFFFF, which tells Excel to recompile the project from source when the workbook opens.
Formats: [MS-OVBA] (compression, ``dir`` stream, ``PROJECT`` stream) inside an
[MS-CFB] version 3 compound file (512-byte sectors, 64-byte mini stream).
"""
import struct
from pathlib import Path

# ---------------------------------------------------------------- compression (MS-OVBA 2.4.1)

def _copy_token_help(diff):
    bit_count = 4
    while (1 << bit_count) < diff:
        bit_count += 1
    length_mask = 0xFFFF >> bit_count
    return length_mask, length_mask + 3, bit_count


def _compress_chunk(data, start, end):
    out = bytearray()
    cur = start
    while cur < end:
        flag_pos = len(out)
        out.append(0)
        flags = 0
        for bit in range(8):
            if cur >= end:
                break
            diff = cur - start
            best_len, best_off = 0, 0
            if diff > 0:
                _, max_len, bit_count = _copy_token_help(diff)
                limit = min(max_len, end - cur)
                cand = cur - 1
                while cand >= start:
                    ln = 0
                    while ln < limit and data[cand + ln] == data[cur + ln]:
                        ln += 1
                    if ln > best_len:
                        best_len, best_off = ln, cur - cand
                        if ln == limit:
                            break
                    cand -= 1
            if best_len >= 3:
                _, _, bit_count = _copy_token_help(diff)
                token = ((best_off - 1) << (16 - bit_count)) | (best_len - 3)
                out += struct.pack("<H", token)
                flags |= 1 << bit
                cur += best_len
            else:
                out.append(data[cur])
                cur += 1
        out[flag_pos] = flags
    if len(out) > 4096:  # raw chunk (only possible with a full 4096-byte input chunk)
        raw = bytes(data[start:end]).ljust(4096, b"\x00")
        return struct.pack("<H", (4096 - 1) | 0x3000) + raw
    return struct.pack("<H", ((len(out) + 2 - 3) & 0x0FFF) | 0x3000 | 0x8000) + bytes(out)


def compress(data: bytes) -> bytes:
    out = bytearray(b"\x01")
    pos = 0
    while pos < len(data):
        end = min(pos + 4096, len(data))
        out += _compress_chunk(data, pos, end)
        pos = end
    return bytes(out)

# ---------------------------------------------------------------- PROJECT data encryption (2.4.3)

def _encrypt(data: bytes, project_id: str, seed: int) -> str:
    version = 2
    proj_key = sum(project_id.encode("ascii")) & 0xFF
    version_enc = seed ^ version
    proj_key_enc = seed ^ proj_key
    unenc1, enc1, enc2 = proj_key, proj_key_enc, version_enc
    out = bytearray([seed, version_enc, proj_key_enc])

    def put(b):
        nonlocal unenc1, enc1, enc2
        be = b ^ ((enc2 + unenc1) & 0xFF)
        out.append(be)
        enc2, enc1, unenc1 = enc1, be, b

    for _ in range((seed & 6) // 2):
        put(0x07)
    for b in struct.pack("<I", len(data)):
        put(b)
    for b in data:
        put(b)
    return out.hex().upper()


def _decrypt(hexstr: str) -> bytes:
    d = bytes.fromhex(hexstr)
    seed, version_enc, proj_key_enc = d[0], d[1], d[2]
    proj_key = seed ^ proj_key_enc
    unenc1, enc1, enc2 = proj_key, proj_key_enc, version_enc
    i = 3

    def get():
        nonlocal i, unenc1, enc1, enc2
        be = d[i]
        i += 1
        b = be ^ ((enc2 + unenc1) & 0xFF)
        enc2, enc1, unenc1 = enc1, be, b
        return b

    for _ in range((seed & 6) // 2):
        get()
    n = struct.unpack("<I", bytes(get() for _ in range(4)))[0]
    return bytes(get() for _ in range(n))

# ---------------------------------------------------------------- dir stream records (2.3.4.2)

def _rec(rid, payload=b""):
    return struct.pack("<HI", rid, len(payload)) + payload


def _dir_stream(modules, codepage=1252):
    enc = "cp1252"
    b = bytearray()
    b += _rec(0x0001, struct.pack("<I", 1))          # SysKind Win32
    b += _rec(0x0002, struct.pack("<I", 0x409))      # Lcid
    b += _rec(0x0014, struct.pack("<I", 0x409))      # LcidInvoke
    b += _rec(0x0003, struct.pack("<H", codepage))   # CodePage
    b += _rec(0x0004, b"VBAProject")                 # Name
    b += _rec(0x0005) + _rec(0x0040)                 # DocString (+ unicode)
    b += _rec(0x0006) + _rec(0x003D)                 # HelpFilePath (+ 2)
    b += _rec(0x0007, struct.pack("<I", 0))          # HelpContext
    b += _rec(0x0008, struct.pack("<I", 0))          # LibFlags
    b += struct.pack("<HIIH", 0x0009, 4, 1, 0)       # Version (Reserved=4, major, minor)
    b += _rec(0x000C) + _rec(0x003C)                 # Constants (+ unicode)
    # reference to stdole (OLE Automation)
    name = b"stdole"
    b += _rec(0x0016, name) + _rec(0x003E, "stdole".encode("utf-16-le"))
    libid = b"*\\G{00020430-0000-0000-C000-000000000046}#2.0#0#C:\\Windows\\System32\\stdole2.tlb#OLE Automation"
    b += _rec(0x000D, struct.pack("<I", len(libid)) + libid + struct.pack("<IH", 0, 0))
    # modules
    b += _rec(0x000F, struct.pack("<H", len(modules)))
    b += _rec(0x0013, struct.pack("<H", 0xFFFF))
    for m in modules:
        n = m["name"]
        b += _rec(0x0019, n.encode(enc)) + _rec(0x0047, n.encode("utf-16-le"))
        b += _rec(0x001A, n.encode(enc)) + _rec(0x0032, n.encode("utf-16-le"))
        b += _rec(0x001C) + _rec(0x0048)
        b += _rec(0x0031, struct.pack("<I", 0))      # source starts at offset 0 (no p-code)
        b += _rec(0x001E, struct.pack("<I", 0))
        b += _rec(0x002C, struct.pack("<H", 0xFFFF))
        b += struct.pack("<HI", 0x0022 if m["document"] else 0x0021, 0)
        b += struct.pack("<HI", 0x002B, 0)           # module terminator
    b += struct.pack("<HI", 0x0010, 0)               # dir terminator
    return bytes(b)


def _project_stream(modules, project_id):
    lines = [f'ID="{project_id}"']
    for m in modules:
        lines.append(f"Document={m['name']}/&H00000000" if m["document"] else f"Module={m['name']}")
    cmg = _encrypt(struct.pack("<I", 0), project_id, 0x5A)  # no protection state
    dpb = _encrypt(bytes([0x00]), project_id, 0x99)         # no password
    gc = _encrypt(bytes([0xFF]), project_id, 0xB7)          # project visible
    lines += ['Name="VBAProject"', 'HelpContextID="0"', 'VersionCompatible32="393222000"',
              f'CMG="{cmg}"', f'DPB="{dpb}"', f'GC="{gc}"',
              "", "[Host Extender Info]",
              "&H00000001={3832D640-CF90-11CF-8E43-00A0C911005A};VBE;&H00000000",
              "", "[Workspace]"]
    lines += [f"{m['name']}=0, 0, 0, 0, C" for m in modules]
    return ("\r\n".join(lines) + "\r\n").encode("cp1252")


def _projectwm(modules):
    b = bytearray()
    for m in modules:
        b += m["name"].encode("cp1252") + b"\x00" + m["name"].encode("utf-16-le") + b"\x00\x00"
    return bytes(b + b"\x00\x00")

# ---------------------------------------------------------------- compound file (MS-CFB v3)

SECT, MINI, CUTOFF = 512, 64, 4096
FREE, END, FATSECT, NOSTREAM = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD, 0xFFFFFFFF


def _key(name):
    return (len(name), name.upper())


def _write_cfb(tree):
    """``tree``: ``{"name", "children"}`` for storages, ``{"name", "data"}`` for streams."""
    entries = []  # dicts: name, type, data, children(idx)

    def add(node, typ):
        idx = len(entries)
        e = {"name": node["name"], "type": typ, "data": node.get("data", b""), "kids": [],
             "left": NOSTREAM, "right": NOSTREAM, "child": NOSTREAM, "start": END, "size": 0}
        entries.append(e)
        if "children" in node:
            for ch in node["children"]:
                e["kids"].append(add(ch, 1 if "children" in ch else 2))
        return idx

    add(tree, 5)

    def bst(idxs):
        if not idxs:
            return NOSTREAM
        idxs = sorted(idxs, key=lambda i: _key(entries[i]["name"]))
        mid = len(idxs) // 2
        root = idxs[mid]
        entries[root]["left"] = bst(idxs[:mid])
        entries[root]["right"] = bst(idxs[mid + 1:])
        return root

    def paint(i, depth, out):
        if i == NOSTREAM:
            return
        out.append((i, depth))
        paint(entries[i]["left"], depth + 1, out)
        paint(entries[i]["right"], depth + 1, out)

    for e in entries:
        e["color"] = 1
    for e in entries:
        if e["kids"]:
            e["child"] = bst(e["kids"])
            # valid red-black tree: median splits leave every null link at depth D or D+1,
            # so painting the deepest level red keeps the same black height on every path
            nodes = []
            paint(e["child"], 0, nodes)
            deepest = max(d for _, d in nodes)
            for i, d in nodes:
                if d == deepest and d > 0:
                    entries[i]["color"] = 0

    # mini stream
    mini = bytearray()
    minifat = []
    big = []
    for e in entries:
        if e["type"] != 2:
            continue
        e["size"] = len(e["data"])
        if e["size"] == 0:
            e["start"] = END
        elif e["size"] < CUTOFF:
            n = -(-e["size"] // MINI)
            e["start"] = len(minifat)
            minifat += [len(minifat) + i + 1 for i in range(n - 1)] + [END]
            mini += e["data"] + b"\x00" * (n * MINI - e["size"])
        else:
            big.append(e)
    n_dir = -(-len(entries) * 128 // SECT)
    n_minifat = -(-len(minifat) * 4 // SECT) if minifat else 0
    n_mini = -(-len(mini) // SECT)
    n_big = sum(-(-len(e["data"]) // SECT) for e in big)
    n_fat = 1
    while True:
        total = n_fat + n_dir + n_minifat + n_mini + n_big
        if n_fat * (SECT // 4) >= total:
            break
        n_fat += 1
    assert n_fat <= 109
    fat = [FREE] * (n_fat * (SECT // 4))
    pos = 0

    def chain(count):
        nonlocal pos
        first = pos
        for i in range(count):
            fat[pos + i] = pos + i + 1 if i < count - 1 else END
        pos += count
        return first if count else END

    for i in range(n_fat):
        fat[i] = FATSECT
    pos = n_fat
    dir_start = chain(n_dir)
    minifat_start = chain(n_minifat)
    mini_start = chain(n_mini)
    for e in big:
        e["start"] = chain(-(-len(e["data"]) // SECT))
    root = entries[0]
    root["start"] = mini_start if n_mini else END
    root["size"] = len(mini)

    def pad(b, n):
        return bytes(b) + b"\x00" * (n - len(b))

    direntries = bytearray()
    for e in entries:
        nm = e["name"].encode("utf-16-le") + b"\x00\x00"
        direntries += pad(nm, 64) + struct.pack("<HBBIII", len(nm), e["type"], e["color"], e["left"], e["right"], e["child"])
        direntries += b"\x00" * 16 + struct.pack("<I", 0) + b"\x00" * 16
        direntries += struct.pack("<IQ", e["start"], e["size"])
    while len(direntries) % SECT:
        direntries += pad(b"", 64) + struct.pack("<HBBIII", 0, 0, 0, NOSTREAM, NOSTREAM, NOSTREAM) + b"\x00" * 36 + struct.pack("<IQ", 0, 0)
    mf = bytearray(b"".join(struct.pack("<I", x) for x in minifat))
    mf += b"\xff" * ((-len(mf)) % SECT)

    hdr = bytearray()
    hdr += bytes.fromhex("D0CF11E0A1B11AE1") + b"\x00" * 16
    hdr += struct.pack("<HHHHH", 0x003E, 0x0003, 0xFFFE, 9, 6) + b"\x00" * 6
    hdr += struct.pack("<IIIIIIIIII", 0, n_fat, dir_start, 0, CUTOFF,
                       minifat_start if n_minifat else END, n_minifat, END, 0, 0)[:40]
    hdr = hdr[:76]
    difat = [i for i in range(n_fat)] + [FREE] * (109 - n_fat)
    hdr += b"".join(struct.pack("<I", x) for x in difat)
    assert len(hdr) == 512
    body = bytearray()
    body += b"".join(struct.pack("<I", x) for x in fat)
    body += direntries
    body += mf if n_minifat else b""
    body += pad(mini, n_mini * SECT)
    for e in big:
        body += pad(e["data"], -(-len(e["data"]) // SECT) * SECT)
    return bytes(hdr + body)

# ---------------------------------------------------------------- whole project

DOC_ATTR = {
    "workbook": "0{00020819-0000-0000-C000-000000000046}",
    "sheet": "0{00020820-0000-0000-C000-000000000046}",
}


def document_source(name, kind, body=""):
    lines = [f'Attribute VB_Name = "{name}"', f'Attribute VB_Base = "{DOC_ATTR[kind]}"',
             "Attribute VB_GlobalNameSpace = False", "Attribute VB_Creatable = False",
             "Attribute VB_PredeclaredId = True", "Attribute VB_Exposed = True",
             "Attribute VB_TemplateDerived = False", "Attribute VB_Customizable = True"]
    return "\r\n".join(lines) + "\r\n" + body


# Fixed project ID and seeds: the same sources always give the same bytes.
PROJECT_ID = "{5C0DA2A0-2018-4C1E-9A0B-5CADA0000002}"


def build(modules, project_id=PROJECT_ID):
    """``modules``: dicts with ``name``, ``source`` (str) and ``document`` (bool)."""
    vba_children = [{"name": "_VBA_PROJECT", "data": struct.pack("<HHBH", 0x61CC, 0xFFFF, 0, 0)},
                    {"name": "dir", "data": compress(_dir_stream(modules))}]
    for m in modules:
        src = m["source"].replace("\r\n", "\n").replace("\n", "\r\n")
        vba_children.append({"name": m["name"], "data": compress(src.encode("cp1252"))})
    tree = {"name": "Root Entry", "children": [
        {"name": "PROJECT", "data": _project_stream(modules, project_id)},
        {"name": "PROJECTwm", "data": _projectwm(modules)},
        {"name": "VBA", "children": vba_children}]}
    return _write_cfb(tree)


# ---------------------------------------------------------------- reading back (for checks)

def decompress(data: bytes) -> bytes:
    """Inverse of :func:`compress` ([MS-OVBA] 2.4.1.3.1)."""
    if not data or data[0] != 1:
        raise ValueError("not an MS-OVBA compressed container")
    out = bytearray()
    pos = 1
    while pos < len(data):
        header = struct.unpack_from("<H", data, pos)[0]
        size = (header & 0x0FFF) + 3
        end = pos + size
        pos += 2
        start = len(out)
        if not header & 0x8000:
            out += data[pos:pos + 4096]
            pos += 4096
            continue
        while pos < end:
            flags = data[pos]
            pos += 1
            for bit in range(8):
                if pos >= end:
                    break
                if flags & (1 << bit):
                    token = struct.unpack_from("<H", data, pos)[0]
                    pos += 2
                    _, _, bit_count = _copy_token_help(len(out) - start)
                    length = (token & (0xFFFF >> bit_count)) + 3
                    offset = (token >> (16 - bit_count)) + 1
                    for _ in range(length):
                        out.append(out[-offset])
                else:
                    out.append(data[pos])
                    pos += 1
    return bytes(out)


# ---------------------------------------------------------------- the panel workbook

EXCEL_DIR = Path(__file__).resolve().parents[2] / "version-2018-excel-filter"
STANDARD_MODULES = ("ScadaParse", "ScadaIO", "ScadaFilter", "ScadaMain", "ScadaSelfTest", "ScadaForm", "ScadaPanel")


def panel_modules(vba_dir: Path = EXCEL_DIR / "vba") -> list:
    """The nine modules of the panel workbook: two document modules and the seven .bas files."""
    mods = [{"name": "ThisWorkbook", "document": True, "source": document_source("ThisWorkbook", "workbook")},
            {"name": "Sheet1", "document": True, "source": document_source("Sheet1", "sheet")}]
    for name in STANDARD_MODULES:
        mods.append({"name": name, "document": False,
                     "source": (vba_dir / f"{name}.bas").read_text(encoding="ascii")})
    return mods


def build_panel_workbook(path: Path, vba_dir: Path = EXCEL_DIR / "vba") -> Path:
    """Write the macro workbook: sheet Filter with the 2018 panel and the VBA project inside."""
    import datetime
    import tempfile

    import xlsxwriter

    path = Path(path)
    with tempfile.TemporaryDirectory() as tmp:
        bin_path = Path(tmp) / "vbaProject.bin"
        bin_path.write_bytes(build(panel_modules(vba_dir)))
        wb = xlsxwriter.Workbook(str(path))
        wb.set_properties({"title": "SCADA filter panel (2018 recreation)",
                           "created": datetime.datetime(2026, 12, 14)})
        wb.set_vba_name("ThisWorkbook")
        wb.add_vba_project(str(bin_path))
        _panel_sheet(wb)
        wb.close()
    return path


def _panel_sheet(wb) -> None:
    ws = wb.add_worksheet("Filter")
    ws.set_vba_name("Sheet1")
    ws.hide_gridlines(2)
    ws.set_column("A:A", 30)
    ws.set_column("B:B", 36)
    ws.set_column("C:C", 3)
    ws.set_column("D:D", 22)
    ws.set_column("E:G", 12)
    ws.set_column("H:H", 12, None, {"hidden": True})
    title = wb.add_format({"bold": True, "font_size": 16, "font_color": "#1F3B57"})
    sub = wb.add_format({"italic": True, "font_color": "#5A6B7B"})
    section = wb.add_format({"bold": True, "font_color": "#FFFFFF", "bg_color": "#1F3B57"})
    label = wb.add_format({"font_color": "#1F3B57"})
    entry = wb.add_format({"bg_color": "#FFF7D6", "border": 1, "border_color": "#C9B458"})
    text_entry = wb.add_format({"bg_color": "#FFF7D6", "border": 1, "border_color": "#C9B458", "num_format": "@"})
    shown = wb.add_format({"bg_color": "#EEF2F6", "border": 1, "border_color": "#B8C4D0"})
    status = wb.add_format({"text_wrap": True, "valign": "top", "bg_color": "#EEF2F6",
                            "border": 1, "border_color": "#B8C4D0"})
    note = wb.add_format({"font_color": "#5A6B7B", "text_wrap": True, "valign": "top"})

    ws.write("A1", "SCADA filter: recreation of the 2018 macro panel", title)
    ws.write("A2", "Load the raw export, choose every how many hours and/or minutes to filter, press Accept.", sub)
    ws.merge_range("A4:B4", "1. Raw export", section)
    ws.write("A5", "File", label)
    ws.write("B5", "", shown)
    ws.write("A6", "Sheet (Excel files)", label)
    ws.write("B6", "", entry)
    ws.write("A7", "Timestamp column", label)
    ws.write("B7", "", entry)
    ws.merge_range("A9:B9", "2. Filter interval", section)
    ws.write("A10", "Hours", label)
    ws.write_number("B10", 0, entry)
    ws.write("A11", "Minutes", label)
    ws.write_number("B11", 10, entry)
    ws.data_validation("B10", {"validate": "list", "source": ["0", "1", "2", "3", "4", "6", "8", "12", "24"]})
    ws.data_validation("B11", {"validate": "list", "source": ["0", "1", "2", "5", "10", "15", "20", "30", "45"]})
    ws.merge_range("A13:B13", "3. Time window (optional)", section)
    ws.write("A14", "From (yyyy-mm-dd hh:mm:ss)", label)
    ws.write_string("B14", "", text_entry)
    ws.write("A15", "To, not included", label)
    ws.write_string("B15", "", text_entry)
    ws.write("A16", "Flag out-of-range values", label)
    ws.write("B16", "No", entry)
    ws.data_validation("B16", {"validate": "list", "source": ["Yes", "No"]})
    ws.write("A18", "Status", label)
    ws.merge_range("B18:G20", "Press Load file to start.", status)
    ws.insert_button("D5", {"macro": "PanelLoadFile", "caption": "Load file",
                            "width": 150, "height": 30, "x_offset": 4})
    ws.insert_button("D10", {"macro": "PanelAccept", "caption": "Accept",
                             "width": 150, "height": 30, "x_offset": 4})
    ws.merge_range("A22:G25",
                   "Each Accept creates a new sheet with one row per time mark and a summary of rows read, "
                   "marks without data and marks in conflict. The original file is not changed. "
                   "Accepts .csv and .xlsx files; text columns are left out.", note)
    ws.activate()


def main(argv=None) -> int:
    import argparse

    ap = argparse.ArgumentParser(description="Build the SCADA filter panel workbook (.xlsm).")
    ap.add_argument("out", nargs="?", default=str(EXCEL_DIR / "scada-reconstructed-workbook.xlsm"))
    args = ap.parse_args(argv)
    print(build_panel_workbook(Path(args.out)))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
