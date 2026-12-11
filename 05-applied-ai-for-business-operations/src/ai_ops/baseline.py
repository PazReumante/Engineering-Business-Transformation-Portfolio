"""Transparent rule baseline: the written protocol, applied as-is (no learning)."""
from .dataset import CRITICAL_THRESHOLD, protocol_score


def explain(row):
    """Return (score, reasons) so a human reviewer can see why a case was flagged."""
    reasons = []
    if row["severity"] >= 4:
        reasons.append("severity %d" % row["severity"])
    if row["age_days"] >= 7:
        reasons.append("open %d days" % row["age_days"])
    if row["dependency_count"] >= 1:
        reasons.append("%d dependants" % row["dependency_count"])
    if row["completeness"] < 0.5:
        reasons.append("completeness %.2f" % row["completeness"])
    score = protocol_score(row["severity"], row["age_days"],
                           row["dependency_count"], row["completeness"])
    return score, reasons


def predict(rows):
    """1 = proposed as critical for HUMAN review. Never an automatic decision."""
    return [int(explain(r)[0] >= CRITICAL_THRESHOLD) for r in rows]


def predict_severity_only(rows):
    """Naive reference: critical iff severity >= 4."""
    return [int(r["severity"] >= 4) for r in rows]


def predict_majority(rows):
    """Reference: never critical (majority class)."""
    return [0 for _ in rows]
