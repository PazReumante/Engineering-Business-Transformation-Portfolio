"""Evaluation of two follow-up orders for unpaid fines: the amount rule and a logistic model.

Primary metric: area under the ROC curve (AUC) on the test year, the chance that a fine
which ended in credit collection is placed above one that did not. Also reported: the
share of collection-bound fines in the first 10, 20 and 30 % of the queue.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import baseline
from .dataset import DATA_FILE, Record, load, split
from .model import LogisticModel

SEED = 42  # only for the bootstrap; the data and the split have no randomness
N_BOOT = 200
QUEUE_SHARES = (0.10, 0.20, 0.30)
EPOCHS = 600


def auc(y_true: Sequence[int], scores: Sequence[float]) -> float:
    """ROC AUC with tied scores sharing their average rank."""
    pairs = sorted(zip(scores, y_true))
    rank_sum, i, n = 0.0, 0, len(pairs)
    while i < n:
        j = i
        while j < n and pairs[j][0] == pairs[i][0]:
            j += 1
        rank_sum += (i + j + 1) / 2 * sum(t for _, t in pairs[i:j])
        i = j
    pos = sum(y_true)
    neg = n - pos
    if not pos or not neg:
        raise ValueError("AUC needs both outcomes in the data")
    return (rank_sum - pos * (pos + 1) / 2) / (pos * neg)


def top_share(y_true: Sequence[int], scores: Sequence[float], ids: Sequence[str],
              share: float) -> float:
    """Share of collection-bound fines among the first ``share`` of the queue.

    Ties are broken by case identifier, so the order is the same on every run.
    """
    k = max(1, int(len(y_true) * share))
    order = sorted(range(len(y_true)), key=lambda i: (-scores[i], ids[i]))[:k]
    return sum(y_true[i] for i in order) / k


def auc_difference_ci(y_true: Sequence[int], model: Sequence[float], rule: Sequence[float],
                      seed: int = SEED, n_boot: int = N_BOOT) -> Tuple[float, float]:
    """95 % bootstrap interval of AUC(model) - AUC(rule), resampling fines (seeded)."""
    rng = random.Random(seed)
    n = len(y_true)
    diffs: List[float] = []
    while len(diffs) < n_boot:
        idx = [rng.randrange(n) for _ in range(n)]
        y = [y_true[i] for i in idx]
        if 0 < sum(y) < n:
            diffs.append(auc(y, [model[i] for i in idx]) - auc(y, [rule[i] for i in idx]))
    diffs.sort()
    return diffs[int(0.025 * n_boot)], diffs[int(0.975 * n_boot) - 1]


def run(records: Optional[List[Record]] = None, path: Path = DATA_FILE,
        n_boot: int = N_BOOT, epochs: int = EPOCHS) -> Dict[str, object]:
    rows = load(path) if records is None else records
    train, val, test = split(rows)  # split by year BEFORE any fitting
    model = LogisticModel(epochs=epochs).fit(train)
    y = [int(r["collection"]) for r in test]  # type: ignore[call-overload]
    ids = [str(r["case_id"]) for r in test]
    scores = {"amount_rule (baseline)": baseline.score(test), "logistic_model": model.score(test)}
    res: Dict[str, Dict[str, float]] = {}
    for name, s in scores.items():
        res[name] = {"auc": auc(y, s)}
        for share in QUEUE_SHARES:
            res[name]["top_%d%%" % round(share * 100)] = top_share(y, s, ids, share)
    low, high = auc_difference_ci(y, scores["logistic_model"], scores["amount_rule (baseline)"],
                                  n_boot=n_boot)
    model_wins = low > 0.0  # fixed before looking at the test year
    val_y = [int(r["collection"]) for r in val]  # type: ignore[call-overload]
    return {
        "split": {"train": len(train), "val": len(val), "test": len(test)},
        "collection_rate": {name: sum(int(r["collection"]) for r in part) / len(part)  # type: ignore[call-overload]
                            for name, part in (("train", train), ("val", val), ("test", test))},
        "validation_auc": {"amount_rule (baseline)": auc(val_y, baseline.score(val)),
                           "logistic_model": auc(val_y, model.score(val))},
        "results": res,
        "auc_difference_ci95": [low, high],
        "selected": "logistic_model" if model_wins else "amount_rule (baseline)",
        "human_review_required": True,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=DATA_FILE, help="events.csv.gz of the public log")
    out = run(path=ap.parse_args().data)
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
