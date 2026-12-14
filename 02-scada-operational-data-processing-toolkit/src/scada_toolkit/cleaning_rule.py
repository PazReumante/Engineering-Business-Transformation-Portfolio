"""SCADA-04: test the cleaning rule "normalised DP +15 %" against real cleanings.

Data: ESWRT reproducibility deposit v1.3 (Su, Y. H., 2026, *Auditable CIP decision support
from single-plant SWRO SCADA*, Zenodo, doi:10.5281/zenodo.21055948). Data CC BY 4.0, code
MIT. Two files are used, copied unchanged into ``data/eswrt/``:

- ``derived_daily_indicator_table.csv``: daily indicators per train against a fixed
  baseline (the deposit does not reset it after each cleaning);
- ``cip_campaign_ledger.csv``: the real cleanings (CIP) per train, anonymised by the deposit.

Only ``dp_pct`` is used: the deposit dictionary does not state the sign of the others.
Besides counting cleanings that the rule preceded, the module measures how much of the time
the rule is on and how many of its episodes end in a real cleaning (precision), with the
deposit's own episode method: 7-day trailing median, episodes less than 14 days apart are
merged, and an episode counts as acted on when a cleaning falls between 3 days before its
start and 21 days after its end.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

THRESHOLD = 0.15
DAYS_BEFORE = 7
MERGE_GAP_DAYS = 14
LEAD_DAYS = 3
LAG_DAYS = 21


def load(folder) -> tuple[pd.DataFrame, pd.DataFrame]:
    daily = pd.read_csv(Path(folder, "derived_daily_indicator_table.csv"))
    if (daily["basis"] == "n3").any():
        daily = daily[daily["basis"] == "n3"]
    cip = pd.read_csv(Path(folder, "cip_campaign_ledger.csv"))
    return daily, cip


def before_each_cleaning(daily: pd.DataFrame, cip: pd.DataFrame, threshold: float = THRESHOLD) -> pd.DataFrame:
    """Median normalised DP in the days before each real cleaning, and whether it passed the threshold."""
    rows = []
    for _, c in cip.iterrows():
        t = daily[(daily.train == c.train) & (daily.day_index < c.day_index)
                  & (daily.day_index >= c.day_index - DAYS_BEFORE)]
        dp = t["dp_pct"].median() if len(t) else float("nan")
        rows.append({"train": c.train, "cleaning": c.episode, "day": int(c.day_index), "stage": c.stage,
                     "dp_norm_median_7d_before": None if pd.isna(dp) else round(float(dp), 3),
                     "above_threshold": None if pd.isna(dp) else bool(dp >= threshold)})
    return pd.DataFrame(rows)


def episodes(on: pd.Series) -> list[list[int]]:
    """Merge the days when the rule is on into episodes (gaps up to MERGE_GAP_DAYS days)."""
    ep: list[list[int]] = []
    for x in on[on].index:
        if ep and x - ep[-1][1] <= MERGE_GAP_DAYS:
            ep[-1][1] = x
        else:
            ep.append([x, x])
    return ep


def operating_characteristic(daily: pd.DataFrame, cip: pd.DataFrame, threshold: float) -> dict:
    """Share of days the rule is on, its episodes and how many end in a real cleaning."""
    days = on_days = 0
    acted: list[bool] = []
    for train in sorted(daily.train.unique()):
        s = 1 + daily[daily.train == train].set_index("day_index")["dp_pct"].dropna().sort_index()
        on = s.rolling(7, min_periods=4).median() - 1 >= threshold
        days += len(on)
        on_days += int(on.sum())
        cleanings = cip[cip.train == train].day_index.tolist()
        acted += [any(a - LEAD_DAYS <= c <= b + LAG_DAYS for c in cleanings) for a, b in episodes(on)]
    return {"dp_threshold": threshold,
            "days_on_pct": round(on_days / days * 100) if days else None,
            "episodes": len(acted),
            "episodes_ending_in_cleaning": sum(acted),
            "precision_pct": round(sum(acted) / len(acted) * 100) if acted else None}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Evaluate the normalised-DP cleaning rule on ESWRT data.")
    ap.add_argument("folder", help="folder with the two ESWRT CSV files")
    ap.add_argument("--out", help="optional CSV with one row per real cleaning")
    args = ap.parse_args(argv)
    daily, cip = load(args.folder)
    before = before_each_cleaning(daily, cip)
    if args.out:
        before.to_csv(args.out, index=False)
    known = before["above_threshold"].dropna()
    print(f"{int(known.sum())} of {len(known)} cleanings had normalised DP >= {THRESHOLD:.0%} "
          f"in the {DAYS_BEFORE} days before")
    print(pd.DataFrame([operating_characteristic(daily, cip, t) for t in (0.10, 0.15, 0.20)]).to_string(index=False))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
