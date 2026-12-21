"""Convert the Road Traffic Fine Management Process log to a compact CSV.

One row per event, in the log's own order (case, then time). Nothing is
filtered or added: timestamps become the local calendar date (Europe/Rome),
activity names are kept verbatim, and three unused columns
(org:resource, matricola, lifecycle:transition) are dropped.
Needs pandas and pyarrow (not used by the project's code or tests).

Usage: python convert_log.py roadtraffic.parquet events.csv.gz
"""
import sys

import pandas as pd

COLUMNS = {
    "case:concept:name": "case_id",
    "concept:name": "activity",
    "date": "date",
    "amount": "amount",
    "expense": "expense",
    "paymentAmount": "payment_amount",
    "totalPaymentAmount": "total_payment_amount",
    "points": "points",
    "article": "article",
    "vehicleClass": "vehicle_class",
    "dismissal": "dismissal",
    "notificationType": "notification_type",
    "lastSent": "last_sent",
}


def main(src: str, dst: str) -> None:
    df = pd.read_parquet(src)
    df["date"] = df["time:timestamp"].dt.tz_convert("Europe/Rome").dt.date
    for col in ("points", "article"):
        df[col] = df[col].astype("Int64")
    df = df.sort_values(["case:concept:name", "time:timestamp"], kind="stable")
    out = df[list(COLUMNS)].rename(columns=COLUMNS)
    out.to_csv(dst, index=False, float_format="%.2f",
               compression={"method": "gzip", "mtime": 0})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
