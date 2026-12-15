"""Build eswrt.json, the cleaning history that the web analyzer loads, from data/eswrt/.

The file holds, per train, the day index and the normalised differential-pressure rise
(``dp_pct``, rounded to 5 decimals) on the ``n3`` basis, and the 18 cleanings of the plant log.
Source: ESWRT, Su (2026), https://doi.org/10.5281/zenodo.21055948, data CC BY 4.0.

Run from the project folder: ``python version-today-analyzer/build_eswrt_json.py``.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "eswrt"


def build(data_dir: Path = DATA) -> dict:
    daily: dict[str, list] = {}
    with open(data_dir / "derived_daily_indicator_table.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["basis"] != "n3" or r["dp_pct"] == "":
                continue
            daily.setdefault(r["train"], []).append([int(r["day_index"]), round(float(r["dp_pct"]), 5)])
    with open(data_dir / "cip_campaign_ledger.csv", newline="") as f:
        cip = [[r["train"], int(r["day_index"]), r["stage"], r["episode"]] for r in csv.DictReader(f)]
    return {"daily": daily, "cip": cip}


def main() -> int:
    out = HERE / "eswrt.json"
    out.write_text(json.dumps(build(), separators=(",", ":")))
    print(out)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
