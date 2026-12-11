import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_ops import baseline, dataset, evaluate  # noqa: E402
from ai_ops.model import LogisticModel  # noqa: E402


def test_generator_is_reproducible_and_labelled_synthetic():
    a, b = dataset.generate(200, 7), dataset.generate(200, 7)
    assert a == b
    assert a != dataset.generate(200, 8)
    assert all(r["synthetic"] and r["incident_id"].startswith("SYN-") for r in a)
    assert 0.03 < sum(r["critical"] for r in a) / len(a) < 0.5


def test_split_is_disjoint_stratified_and_complete():
    rows = dataset.generate(1000, 1)
    tr, va, te = dataset.split(rows, 1)
    ids = [r["incident_id"] for p in (tr, va, te) for r in p]
    assert len(ids) == len(set(ids)) == 1000
    rates = [sum(r["critical"] for r in p) / len(p) for p in (tr, va, te)]
    assert max(rates) - min(rates) < 0.02


def test_protocol_rules_known_cases():
    hi = {"severity": 5, "age_days": 8, "dependency_count": 1, "completeness": 0.9}
    lo = {"severity": 2, "age_days": 1, "dependency_count": 0, "completeness": 0.9}
    assert baseline.predict([hi, lo]) == [1, 0]
    assert "severity 5" in baseline.explain(hi)[1]


def test_scaler_uses_train_statistics_only():
    rows = dataset.generate(500, 3)
    tr, va, _ = dataset.split(rows, 3)
    m = LogisticModel(epochs=5).fit(tr)
    n = len(tr)
    assert abs(m.mean[0] - sum(r["age_days"] for r in tr) / n) < 1e-9


def test_metrics_and_end_to_end_is_deterministic():
    m = evaluate.metrics([1, 1, 0, 0], [1, 0, 1, 0])
    assert m["recall"] == 0.5 and m["precision"] == 0.5 and m["false_positives"] == 1
    r1, r2 = evaluate.run(n=800, seed=5), evaluate.run(n=800, seed=5)
    assert r1 == r2 and r1["human_review_required"] is True
    assert r1["selected"] in ("logistic_model", "protocol_rules (baseline)")
