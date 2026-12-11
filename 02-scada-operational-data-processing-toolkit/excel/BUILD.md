# Building `scada-reconstructed-workbook.xlsm` (SCADA-02)

The macro-enabled workbook is **rebuilt from scratch** from the five VBA
modules in [`vba/`](vba/). It contains no private original and no real data.
Test data: [`../data/sample_24h.csv`](../data/sample_24h.csv) (100 % synthetic).

Status: the `.bas` modules are delivered; the `.xlsm` is **not** committed yet
(it must be built and tested in desktop Excel, see "Blocker" below).

## Steps (Excel for Windows or Mac, desktop)

1. Open Excel and create a new empty workbook.
2. Open the VBA editor (`Alt+F11` on Windows, `Fn+Option+F11` on Mac).
3. For each file in `vba/`: *File > Import File...* and pick it. Modules:
   `ScadaParse.bas`, `ScadaIO.bas`, `ScadaFilter.bas`, `ScadaMain.bas`,
   `ScadaSelfTest.bas`. Import `ScadaParse.bas` first.
4. *Debug > Compile VBAProject*. There must be no error.
5. Run `RunScadaSelfTests` (`Alt+F8`). Expected: `Passed: N  Failed: 0`.
6. Run `RunScadaFilter`, pick `data/sample_24h.csv`, accept interval `10` and
   an empty range. Expected: a new sheet `scada_filter_<date>_<time>` with
   the summary and 144 marks (see the oracle counts in
   [`../docs/temporal-contract.md`](../docs/temporal-contract.md)).
7. Delete the test output sheets, then *Save As* `Excel Macro-Enabled Workbook
   (*.xlsm)` named exactly `scada-reconstructed-workbook.xlsm` in this folder.
   It is the only `.xlsm` path allowed by CI
   (`.github/forbidden-files-exceptions.txt`).
8. Before committing the file, confirm it holds only the modules and empty
   sheets (no personal name in *File > Info > Inspect Document*).

## Design limits

- No ActiveX, no `Declare` (Windows API), no `CreateObject`, no
  `Scripting.Dictionary`: it runs on Windows and Mac.
- Arrays only; the source file is opened read-only and never modified.
- Application settings (screen updating, calculation, events, alerts, status
  bar) are saved first and restored in every exit path, including errors.
- Output is always a **new** sheet with a unique name.

## Blocker (recorded)

Excel for Mac is installed on the build machine, but this environment cannot
drive the VBA editor (importing modules needs a GUI session and *Trust access
to the VBA project object model*). The modules were therefore **not compiled
nor run in Excel**. Verification so far is static
(`tests/test_excel_vba.py`). The reviewer or the owner must run steps 1-7 and
record the self-test result in the task before the `.xlsm` is committed.
