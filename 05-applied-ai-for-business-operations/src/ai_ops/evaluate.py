"""Evaluation: primary metric = recall of the critical class, with precision and false positives."""
import argparse
import json
import random

from . import baseline
from .dataset import generate, split
from .model import LogisticModel

PRECISION_TOLERANCE = 0.05  # the model must not lose more precision than this vs the baseline


def metrics(y_true, y_pred):
    tp = sum(1 for t, p in zip(y_true, y_pred) if t and p)
    fp = sum(1 for t, p in zip(y_true, y_pred) if not t and p)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t and not p)
    tn = len(y_true) - tp - fp - fn
    return {
        "recall": tp / (tp + fn) if tp + fn else 0.0,
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "false_positives": fp, "false_negatives": fn, "tp": tp, "tn": tn,
        "fp_rate": fp / (fp + tn) if fp + tn else 0.0,
    }


def recall_ci(y_true, y_pred, seed, n_boot=500):
    """95 % bootstrap interval of recall (seeded)."""
    rng = random.Random(seed)
    pairs = [(t, p) for t, p in zip(y_true, y_pred) if t]
    vals = []
    for _ in range(n_boot):
        s = [rng.choice(pairs) for _ in pairs]
        vals.append(sum(p for _, p in s) / len(s))
    vals.sort()
    return vals[int(0.025 * n_boot)], vals[int(0.975 * n_boot) - 1]


def run(n=6000, seed=42):
    rows = generate(n, seed)
    train, val, test = split(rows, seed)  # split BEFORE any transformation
    model = LogisticModel().fit(train)
    model.tune_threshold(val)
    y = [r["critical"] for r in test]
    preds = {
        "majority": baseline.predict_majority(test),
        "severity_only": baseline.predict_severity_only(test),
        "protocol_rules (baseline)": baseline.predict(test),
        "logistic_model": model.predict(test),
    }
    res = {k: metrics(y, p) for k, p in preds.items()}
    for k in ("protocol_rules (baseline)", "logistic_model"):
        res[k]["recall_ci95"] = recall_ci(y, preds[k], seed)
    b, m = res["protocol_rules (baseline)"], res["logistic_model"]
    model_wins = (m["recall"] > b["recall"]
                  and m["precision"] >= b["precision"] - PRECISION_TOLERANCE)
    return {
        "seed": seed, "n": n,
        "split": {"train": len(train), "val": len(val), "test": len(test)},
        "critical_rate_test": sum(y) / len(y),
        "threshold": model.threshold,
        "results": res,
        "selected": "logistic_model" if model_wins else "protocol_rules (baseline)",
        "human_review_required": True,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--n", type=int, default=6000)
    ap.add_argument("--seed", type=int, default=42)
    out = run(**vars(ap.parse_args()))
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
