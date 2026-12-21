# Building the 2026 workbooks

These steps refresh the committed workbooks, views and findings. Run them from the project folder.

1. Generate both workbooks with formulas, and the findings, in place:

   ```bash
   PYTHONPATH=src python -m opcontrol.build
   ```

   The new workbooks have no computed values yet, so `tests/test_workbooks.py` fails until step 2 is done.

2. Recalculate both workbooks with LibreOffice, without opening a window, and put the result back:

   ```bash
   soffice --headless --calc --convert-to xlsx:"Calc MS Excel 2007 XML" \
     --outdir recalculated version-2026-excel-control/*.xlsx
   mv recalculated/*.xlsx version-2026-excel-control/
   ```

   The committed files are this LibreOffice output (LibreOffice 24.2), so they carry the computed values; the formulas are unchanged. Opening each file in Excel and saving it gives the same result.

3. The PNG views in `views/` are the print areas of each sheet, exported to PDF with LibreOffice and converted with `pdftoppm -r 80`.

4. `python -m pytest -q tests` checks that every computed cell of the committed workbooks equals the Python rules in `opcontrol.rules_2026`.
