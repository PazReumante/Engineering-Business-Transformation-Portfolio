# Building `scada-reconstructed-workbook.xlsm` (SCADA-02)

[Español](BUILD.es.md)

The macro workbook recreates the 2018 filter box as a panel on the sheet `Filter`:
**Load file**, hour and minute lists, an optional time window, **Accept**. It holds
only the panel and the seven VBA modules in [`vba/`](vba/): no data, no private
original.

## How it is built

It is generated from the `.bas` sources, without Excel:

```bash
cd 02-scada-operational-data-processing-toolkit
PYTHONPATH=src python -m scada_toolkit.vba_project
```

`scada_toolkit.vba_project` writes the VBA project (`vbaProject.bin`) from source
code following [MS-OVBA], with no compiled code, so Excel compiles the modules
when the workbook opens. XlsxWriter writes the panel sheet, the lists and the two
buttons. The output is deterministic: the same sources give the same bytes, and
`tests/test_vba_project.py` fails if the committed workbook does not match the
`.bas` files. **Rebuild and commit the workbook after any change in `vba/`.**

Modules: `ScadaParse`, `ScadaIO`, `ScadaFilter`, `ScadaMain`, `ScadaSelfTest`
(filter engine and self-tests), `ScadaForm` (logic behind the panel) and
`ScadaPanel` (the two button macros).

## Use it

1. Open the workbook in desktop Excel (Windows or Mac) and enable macros.
2. Press **Load file** and choose a raw export, for example
   [`../data/nrel_2h.csv`](../data/nrel_2h.csv). The panel fills in the
   timestamp column and proposes the time window of the file.
3. Pick the hours and/or minutes (for example 0 h and 10 min) and press
   **Accept**. A new sheet appears with one row per time mark and a summary of
   rows read, marks without data and marks in conflict.
4. Optional: run `RunScadaSelfTests` (`Alt+F8`). Expected: `Failed: 0`.

`RunScadaFilter` still works from `Alt+F8` with the step-by-step dialogs.

## Checks without Excel

- `tests/test_vba_project.py`: every module stream decompresses back to its
  `.bas` source, the project opens with `olefile`, and the buttons point to
  `PanelLoadFile` and `PanelAccept`.
- `tests/test_excel_vba.py`: static rules on every `.bas` (below).
- LibreOffice imports all nine modules (the seven above plus the workbook and
  sheet modules) and links both buttons (checked by hand
  during development; LibreOffice does not run Excel VBA faithfully, so it is
  not a test of behaviour).

In desktop Excel, `RunScadaSelfTests` checks the filter against expected values
written by hand from the temporal contract. The expected result is `Failed: 0`.

## Design limits

- No ActiveX, no `Declare` (Windows API), no `CreateObject`, no
  `Scripting.Dictionary`: it runs on Windows and Mac. The panel uses sheet
  cells and form buttons instead of a UserForm, so it needs no designer file.
- Arrays only; the source file is opened read-only and never modified.
- Application settings (screen updating, calculation, events, alerts, status
  bar) are saved first and restored in every exit path, including errors.
- Output is always a **new** sheet with a unique name.

[MS-OVBA]: https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/
