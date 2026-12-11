# SCADA Operational Data Processing Toolkit

SCADA-00: synthetic reverse-osmosis plant data (no real data).
See [docs/data-dictionary.md](docs/data-dictionary.md).

```bash
pip install -r requirements.txt
python -m pytest tests          # from this directory
```

## SCADA-02 — Excel macro filter

VBA modules in [`excel/vba/`](excel/vba/) filter a CSV/XLSX to exact 10 / 60 /
N-minute marks into a new sheet. Build steps: [`excel/BUILD.md`](excel/BUILD.md).
Docs: [EN](docs/excel-filter.md) · [ES](docs/excel-filter.es.md). Not yet run
in desktop Excel (blocker recorded in BUILD.md).
