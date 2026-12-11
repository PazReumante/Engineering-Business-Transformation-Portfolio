"""Seeded synthetic generator of operational exceptions (100 % synthetic, no real data).

Each record is one incident. The label ``critical`` is produced by a written
protocol (see ``protocol_score``) plus reviewer-judgement noise near the boundary.
"""
import random

INCIDENT_TYPES = (
    "missing_data", "duplicate_record", "late_approval",
    "sync_failure", "quality_deviation", "access_issue",
)
FEATURES = ("age_days", "severity", "completeness", "dependency_count")
CRITICAL_THRESHOLD = 5.0
# Std. dev. of the reviewer-judgement noise added to the protocol score. Justification: two
# reviewers applying the same protocol disagree on cases near the threshold (about one score
# point). Noise is on the score, not a random label flip, so only borderline cases change.
LABEL_NOISE_SD = 0.8
SEVERITY_POINTS = {1: 0, 2: 0, 3: 1, 4: 2, 5: 4}


def protocol_score(severity, age_days, dependency_count, completeness):
    """Written protocol: points for severity, age, dependants and missing information."""
    pts = SEVERITY_POINTS[severity]
    pts += 2 if age_days >= 14 else (1 if age_days >= 7 else 0)
    pts += 2 if dependency_count >= 3 else (1 if dependency_count >= 1 else 0)
    pts += 1 if completeness < 0.5 else 0
    return float(pts)


def generate(n, seed):
    """Return ``n`` synthetic incidents as a list of dicts, reproducible from ``seed``."""
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        severity = rng.choices([1, 2, 3, 4, 5], weights=[30, 28, 24, 13, 5])[0]
        age = min(60, int(rng.expovariate(1 / 6.0)))
        completeness = round(min(1.0, max(0.0, rng.betavariate(5, 2))), 2)
        deps = min(6, int(rng.expovariate(1 / 1.2)))
        score = protocol_score(severity, age, deps, completeness)
        noisy = score + rng.gauss(0.0, LABEL_NOISE_SD)
        rows.append({
            "incident_id": "SYN-%05d" % i,
            "incident_type": rng.choice(INCIDENT_TYPES),
            "age_days": age,
            "severity": severity,
            "completeness": completeness,
            "dependency_count": deps,
            "critical": int(noisy >= CRITICAL_THRESHOLD),
            "synthetic": True,
        })
    return rows


def split(rows, seed, fractions=(0.6, 0.2, 0.2)):
    """Stratified train/validation/test split. Must be called BEFORE any fitting/scaling."""
    rng = random.Random(seed)
    parts = ([], [], [])
    for label in (0, 1):
        grp = [r for r in rows if r["critical"] == label]
        rng.shuffle(grp)
        a = int(len(grp) * fractions[0])
        b = a + int(len(grp) * fractions[1])
        parts[0].extend(grp[:a])
        parts[1].extend(grp[a:b])
        parts[2].extend(grp[b:])
    for p in parts:
        rng.shuffle(p)
    return parts
