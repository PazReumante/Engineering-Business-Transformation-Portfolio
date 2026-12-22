# SCADA-01 — Temporal contract of the sampling filter

[Español](temporal-contract.es.md)

Status: Proposed (review: Data & AI Engineer; approval and merge: project owner)
Executable form: [`tests/test_oracles.py`](../tests/test_oracles.py).

This document defines **what** the SCADA sampling filter (SCADA-02) must
return when it reduces a high-frequency series (typically 1 Hz) to fixed
marks every 10 or 60 minutes. It does not define the implementation. It is tested
with hand-written cases and with the public NREL export (see [data-dictionary.md](data-dictionary.md)).

If this document and the oracle disagree, the document wins and the oracle is
the defect to fix.

## 1. Definitions

| Term | Meaning |
|---|---|
| Timestamp | Naive wall-clock date-time (no timezone), second resolution or finer |
| Window | Half-open interval `[start, start + duration)` |
| Step | Distance between marks: 600 s (10 min) or 3600 s (60 min) |
| Mark | `start + k × step`, `k = 0 … duration/step − 1` |
| Day | Window of 24 h starting at `D 00:00:00` |
| Shift | Window of 12 h starting at a step-aligned anchor (e.g. 00:00/12:00 or 20:00/08:00) |

## 2. Window and expected counts

The window is **half-open**: `start` is included, `start + duration` is not.
For a day `D`: `[D 00:00:00, D+1 00:00:00)`, conventionally written
`[00:00:00, 24:00:00)`.

| Window | Step | Marks | First | Last |
|---|---|---|---|---|
| Day (24 h) | 10 min | **144** | 00:00:00 | 23:50:00 |
| Day (24 h) | 60 min | **24** | 00:00:00 | 23:00:00 |
| Shift (12 h) | 10 min | **72** | anchor | anchor + 11:50:00 |
| Shift (12 h) | 60 min | **12** | anchor | anchor + 11:00:00 |

Consequences:

- `D+1 00:00:00` belongs to day `D+1`, never to `D`. Two consecutive shifts
  partition the day without overlap (72 + 72 = 144; 12 + 12 = 24).
- A shift may cross midnight (e.g. 20:00 → 08:00); it still has 72 / 12 marks.
- The step must divide the duration and the start must be aligned to the step;
  otherwise the request is rejected (`ValueError`), never rounded.
- Shift anchors are a configuration parameter. No default anchor is claimed to
  represent any real plant's shift pattern.

## 3. Reading the input

### 3.1 Header (may be shifted)

Exports often carry preamble lines before the header. The header is the
**first line, among the first 50**, that contains a timestamp source (3.2).
Lines before it are ignored; blank lines after it are ignored. If no such
line exists, the read fails with `HeaderNotFoundError` (no guessing).

### 3.2 Timestamp source

Column names are compared case-insensitively after trimming.

- Single column: `timestamp`, `datetime`, `date_time`, `fecha_hora`.
- Separate date and time pair: `date` + `time`, or `fecha` + `hora`.

If the header holds **more than one** source (two single columns, or a single
column plus a pair) and the caller did not name one, the read fails with
`AmbiguousTimestampError`. When the caller names a source, only that source is
used; a named source absent from the header is an error.

### 3.3 Accepted formats

| Part | Formats |
|---|---|
| Date | `YYYY-MM-DD`, `DD/MM/YYYY` (day first) |
| Time | `HH:MM:SS`, `HH:MM:SS.ffffff` |
| Single column | date + (space or `T`) + time |

Anything else is an **invalid timestamp**: the row is discarded and counted
(`invalid_timestamp`). This includes `24:00:00`, impossible dates
(`2026-02-30`), missing seconds (`00:10`), empty cells and month-first dates
(`03/14/2026` fails as day 3, month 14). Invalid timestamps are never
reinterpreted.

## 4. Exact mode (default and, for now, only mode)

For each mark `m`, the filter looks only at rows whose parsed timestamp is
**exactly equal** to `m` (full precision: `00:10:00.000` matches, `00:10:00.4`
and `00:10:01` do not). It **never** takes the nearest, previous, next or an
interpolated row.

Each mark receives exactly one status:

| Status | Rule | Values returned |
|---|---|---|
| `ok` | At least one row at `m`, all rows equal, every value valid | The row's values |
| `missing` | No valid-timestamp row at `m` | None |
| `conflict` | Two or more rows at `m` with different values | None |
| `invalid_value` | As `ok`, but one or more values invalid (3.4 below) | The row's values as read, plus the list of invalid columns |

Duplicates: rows at the same mark whose values are numerically equal
(`5` = `5.0`) collapse into one; the extra rows are counted in
`duplicates_collapsed`. Duplicates at timestamps that are not marks do not
affect the result.

Rows with a valid timestamp outside the window are counted in
`out_of_window`.

### 4.1 Invalid values

A value is invalid when it is empty, non-numeric, `NaN`, the PLC sentinel
`-9999`, or outside the validity limits of its column (the limits come
from the data dictionary and are passed to the filter). Invalid values are
**reported, not replaced**: cleaning or imputation is a later, explicit step.

## 5. Output and invariant

The filter returns one result per expected mark, in order, and these counters:

`expected, ok, missing, conflict, invalid_value, duplicates_collapsed, invalid_timestamp, out_of_window`

Invariant, checked by every oracle test:

```text
expected = ok + missing + conflict + invalid_value = number of marks
```

## 6. Edge cases covered by the oracle

| Case | Expected behaviour | Tests |
|---|---|---|
| Counts | 144 / 24 per day, 72 / 12 per shift, 24:00 excluded | `test_mark_counts`, `test_day_is_union_of_two_shifts` |
| Midnight | 00:00 belongs to the next day; shift across midnight keeps 72 marks; literal `24:00:00` invalid | `test_midnight_belongs_to_next_day`, `test_shift_crossing_midnight_has_72_marks`, `test_literal_2400_is_invalid_timestamp` |
| Never nearest | ±1 s rows do not fill a mark; missing counted | `test_exact_match_never_nearest`, `test_fractional_seconds` |
| Shifted header | Preamble skipped; no header in 50 lines is an error | `test_shifted_header`, `test_header_not_found` |
| Date and time separate | Same result as the single column (ISO and day-first) | `test_separate_date_time_equals_combined`, `test_spanish_pair_and_ambiguous_dates_not_guessed` |
| Two candidate columns | Error unless one is named; naming one changes the result | `test_two_candidates_*`, `test_single_and_pair_candidates_is_ambiguous` |
| Duplicates | Equal ones collapse; different ones are `conflict` | `test_identical_duplicates_collapse`, `test_conflicting_duplicates_are_conflict` |
| Invalid | Bad timestamps discarded and counted; bad values flagged, not replaced | `test_invalid_timestamps_counted_and_mark_missing`, `test_invalid_values_flagged_not_replaced` |
| Random series | Invariant and missing count hold (5 seeds) | `test_invariant_random` |
| Public NREL data | Two hours at 0.25 s: marks, invariant and missing count checked with an independent set lookup | `test_nrel_2h_cross_check` |

## 7. Decisions and alternatives

| Decision | Alternatives considered | Why this one | Consequence |
|---|---|---|---|
| Half-open window | Closed `[00:00, 24:00]` (145 marks) | No double counting between consecutive days/shifts | 24:00 must be read as next-day 00:00 by the reader of reports |
| Exact match only | Nearest within tolerance; previous value (forward fill) | A tolerance hides gaps and invents data; exactness is auditable | Series with clock jitter show many `missing`; a tolerance mode would need its own ADR and oracle |
| Conflicting duplicates → `conflict` | First wins; last wins; mean | Any pick is a guess | The user sees conflicts and decides |
| Ambiguous source → error | Pick the first column | Silent choice can shift every mark | One extra parameter for files with two candidates |
| `24:00:00` invalid | Normalise to next day 00:00 | Keeps the parser strict and simple | Exports that write `24:00:00` lose that row (counted) |
| Day-first `DD/MM/YYYY` only | Also month-first; auto-detect | Locale of the intended users; no auto-detect guessing | Month-first files must be converted first |
| Oracle in stdlib only | Oracle using pandas | Independent from the library the implementation will likely use | Oracle is slower (≈15 s for the full suite); acceptable for tests |

## 8. Out of scope / limitations

- Timezones and daylight-saving changes: timestamps are naive wall-clock; a
  23 h or 25 h civil day is still treated as 24 h of wall-clock marks.
- Aggregations (means, minimum, maximum over the step) are not part of this
  contract; only point sampling at marks.
- Value validity ranges are inputs, not defined here.

## 9. Verification

```text
pip install pytest
python -m pytest tests/test_oracles.py      # from 02-scada-operational-data-processing-toolkit/
```

SCADA-02 is accepted against this contract only if its filter reproduces the
oracle's statuses, values and counters for every fixture in
`tests/test_oracles.py`.
