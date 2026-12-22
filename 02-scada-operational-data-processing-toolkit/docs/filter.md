# SCADA-03 — Exact temporal filter

Status: proposed. Implements [temporal-contract.md](temporal-contract.md);
the contract wins in any disagreement. Spanish version: [filter.es.md](filter.es.md).

## API

```python
from scada_toolkit.filter import read_scada_csv, select_exact, export_csv

df, time_col = read_scada_csv("data/nrel_2h.csv")             # shifted headers, date+time pairs
selected, report = select_exact(df, time_col, 10,             # interval in minutes
                                start="2026-01-05 08:00:00",  # window [start, end)
                                end="2026-01-05 10:00:00",
                                value_columns=["feed_flow_l_min", "feed_temperature_c"],  # None = all non-timestamp columns
                                ranges={"feed_temperature_c": (0.0, 45.0)})
export_csv(selected, "marks_10min.csv")
```

- `select_exact(df, time_col, interval_min, start=None, end=None, *, value_columns=None, ranges=None)`.
  `time_col` is a column name or a `(date, time)` pair. If `start` is `None` it is the first valid
  timestamp floored to the step; if `end` is `None` it is just after the last valid one.
  A step that does not divide the window, or an unaligned start, raises `ValueError`.
- `selected` has one row per mark: `mark`, `status` (`ok`, `missing`, `conflict`, `invalid_value`),
  `invalid_columns` and the value columns as floats (NaN if absent, in conflict or non-numeric).
  Invalid values are reported, never replaced.
- `report` (dict): `rows_read`, `rows_retained` (= `ok` marks), `expected`, `ok`, `missing`,
  `conflict`, `invalid_value`, `duplicates_collapsed`, `invalid_timestamp`, `out_of_window`,
  plus `start`, `end`, `interval_min`. Invariant: `expected = ok + missing + conflict + invalid_value`.
- **Exact mode**: only rows whose timestamp equals the mark at full precision are used; the nearest,
  previous, next or interpolated row is never taken.
- Ambiguous timestamp sources raise `AmbiguousTimestampError` unless `timestamp=` is given to
  `read_scada_csv`; no header in 50 lines raises `HeaderNotFoundError`.

## Verification

```bash
pip install -r requirements.txt
python -m pytest tests/test_filter.py tests/test_oracles.py
```

`tests/test_filter.py` runs every oracle fixture through both the oracle and the production filter
and requires identical statuses, values and counters.

## Limitations

Naive wall-clock timestamps (no timezone/DST); point sampling only (no aggregation); the CSV reader
loads the whole file in memory; validity ranges are supplied by the caller.
