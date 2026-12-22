# Data: Road Traffic Fine Management Process

Today's version of the case, and the 2026 alert rule adapted in code, run on one public event log: the real record of an information system that managed road traffic fines. Nothing in it comes from a private source, and no value was invented, filtered or smoothed.

| File | What it is |
|---|---|
| `events.csv.gz` | The whole log as CSV: 561,470 events in 150,370 cases, one row per event. |
| `convert_log.py` | The script that produced it from the published log. |

## Source

de Leoni, M. and Mannhardt, F. (2015). *Road Traffic Fine Management Process*. 4TU.ResearchData. <https://doi.org/10.4121/uuid:270fd440-1057-4fb9-89a9-b699b47990f5>.

The log's own metadata describes it as a real-life log from a government source, prepared at Eindhoven University of Technology, with rights stated as "Public". Reuse follows the terms of the 4TU record behind the DOI.

The copy used is `tests/input_data/roadtraffic.parquet` in the pm4py repository, commit `4129361f7b1a4ddd60128a55e999cff0566e463e` (sha256 `0652d3f4eda366fc6c29b129bf192341c58895f31c2055a1e7a201713da65fc1`). Its event and case counts match the counts in the log's metadata.

## What the conversion does

- Timestamps become the local calendar date in Europe/Rome; every timestamp in the log falls at local midnight, so no information is lost.
- Events are ordered by case and then by time, as in the log.
- Three columns the case does not use are dropped: `org:resource`, `matricola` and `lifecycle:transition` (always `complete`). No other column is changed and no row is removed.
- `points` and `article` stay whole numbers; amounts keep two decimals.

`events.csv.gz` has sha256 `9a1f0bd2720c6f95784c5c840b2e6bc7e0412a18b7d46139b094b68bc1f7de1b`. To rebuild it (needs pandas and pyarrow, which the project itself does not use):

```bash
python convert_log.py roadtraffic.parquet events.csv.gz
```

## Columns

| Column | Meaning |
|---|---|
| `case_id` | Identifier of the fine. |
| `activity` | One of 11 steps, from `Create Fine` to `Send for Credit Collection`. |
| `date` | Day of the event. |
| `amount`, `expense` | Amount of the fine and postal expense, in euros. |
| `payment_amount`, `total_payment_amount` | One payment, and the total paid that the system recorded. |
| `points`, `article`, `vehicle_class` | Licence points, legal article and vehicle class. |
| `dismissal` | `NIL` when the fine stands; any other code when it was dismissed. |
| `notification_type`, `last_sent` | Attributes of the notification step, kept as published. |

How the case uses these columns is in [`src/opcontrol/log.py`](../../src/opcontrol/log.py).
