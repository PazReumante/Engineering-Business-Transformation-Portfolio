# 2018 version: Excel macro filter

Spanish version: [README.es.md](README.es.md). Today's version: [`../version-today-analyzer/`](../version-today-analyzer/).

In 2018 I built an Excel filter for the SCADA data of a reverse-osmosis plant. It keeps one reading at each fixed time mark, for example every 10 minutes or every hour, and writes the result to a new sheet. By my account, filtering went from about a week of manual work to 10 to 15 minutes. The original workbook was not kept: the files in this folder rebuild the same method from new code and run it on public data.

## Files

| File | What it holds |
|---|---|
| [`scada-reconstructed-workbook.xlsm`](scada-reconstructed-workbook.xlsm) | The macro panel: **Load file**, hour and minute lists, an optional time window and **Accept**. It holds no data. |
| [`output-2018-exact-marks.xlsx`](output-2018-exact-marks.xlsx) | The filter's output on the public NREL export: one sheet per interval (10 minutes and 1 hour), one row per mark, with its chart. No cell is left empty: where a mark has no valid reading, the cell says why. |
| `panel-2018-recreation.png` | View of the panel, drawn from the workbook's own cells. |
| `output-2018-exact-marks.png` | View of the first marks of the 10-minute sheet and its chart. |
| [`vba/`](vba/) | The seven VBA modules the workbook is built from. |
| [`BUILD.md`](BUILD.md) | How the workbook is built from `vba/` and how it is checked. |

GitHub does not preview Excel files, so the two images below show what the workbooks hold. Both are made by `scada_toolkit.views`.

![The macro panel: Load file and Accept buttons, hour and minute boxes, optional time window and a status box](panel-2018-recreation.png)

![The first marks of the 10-minute sheet in a table, with feed pressure and permeate flow over the run](output-2018-exact-marks.png)

## How to use it

1. Open `scada-reconstructed-workbook.xlsm` in desktop Excel (Windows or Mac) and enable macros.
2. Press **Load file** and choose a raw export, for example [`../data/nrel_2h.csv`](../data/nrel_2h.csv) (2 hours of NREL data).
3. Pick the hours and/or minutes and press **Accept**. A new sheet appears with one row per mark and a summary of rows read, marks without data and marks in conflict.

The same method runs in Python, from the project folder:

```bash
PYTHONPATH=src python -m scada_toolkit.exact_workbook data/nrel_export.csv.gz version-2018-excel-filter/output-2018-exact-marks.xlsx
PYTHONPATH=src python -m scada_toolkit.vba_project    # rebuilds the .xlsm from vba/
```

## Code and tests

The Python code is shared by both versions and lives in [`../src/scada_toolkit/`](../src/scada_toolkit/). The modules of this version are `filter` (exact-mode filter), `exact_workbook` (output workbook) and `vba_project` (macro workbook). Tests: `tests/test_filter.py`, `tests/test_oracles.py`, `tests/test_exact_workbook.py`, `tests/test_vba_project.py` and `tests/test_excel_vba.py`.

## Limits

- Only the reverse-osmosis part of the 2018 filter is recreated. The wastewater variables are not.
- The workbook's self-test has not yet been run in desktop Excel. `BUILD.md` records the checks made without Excel.
- Data: NREL, *Experimental Wave Desalination Data* (2025), CC BY 4.0. Sources and derivation: [`../data/README.md`](../data/README.md).
