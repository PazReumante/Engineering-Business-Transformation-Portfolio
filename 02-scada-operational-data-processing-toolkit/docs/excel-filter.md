# SCADA-02 — Excel macro filter

Task: FRO-31. Implements the exact-mode rule of
[temporal-contract.md](temporal-contract.md) in VBA, from scratch, with
synthetic data only.

## What it does

`RunScadaFilter` (`Alt+F8`):

1. Asks for a CSV or XLSX file (the file is read, never modified).
2. Finds the header in the first 50 lines and the timestamp column. If there
   are several candidates (`timestamp` and `datetime`, `date`+`time`...) it
   asks which one to use.
3. Asks for the interval: 10, 60 or any whole number of minutes.
4. Optional range start / end (end excluded). Empty = day of the first valid
   row, 24 h.
5. Keeps only rows whose timestamp is exactly a mark. It never picks the
   nearest row. Missing marks stay `missing`; conflicting duplicates stay
   `conflict`.
6. Writes a **new sheet** with a summary (rows read, marks expected, retained,
   missing, conflicts, discarded timestamps) and the marks.

If anything fails, the Excel settings are restored and a message is shown.

## Equivalence with the oracles

`RunScadaSelfTests` re-checks, with values written by hand from the contract:
144/24/72/12 marks, midnight, shifts across midnight, fractional seconds,
shifted header, date+time pairs, ambiguity, duplicates, invalid values and bad
windows. These are the same cases as `tests/test_oracles.py`.

## Build and limits

See [../excel/BUILD.md](../excel/BUILD.md). Not yet run in desktop Excel
(blocker recorded there).
