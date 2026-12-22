import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_ops import baseline, dataset, evaluate  # noqa: E402
from ai_ops.model import LogisticModel  # noqa: E402


@pytest.fixture(scope="module")
def records():
    return dataset.load()


@pytest.fixture(scope="module")
def result(records):
    return evaluate.run(records=records, n_boot=10, epochs=15)


def test_records_come_from_the_public_log(records):
    assert dataset.DATA_FILE.is_file()
    ids = [r["case_id"] for r in records]
    assert len(ids) == len(set(ids)) > 100_000
    assert all(r["collection"] in (0, 1) and r["days_to_send"] >= 0 for r in records)


def test_population_rules_on_real_cases():
    events = list(dataset.read_events())
    cases = {}
    for row in events:
        cases.setdefault(row["case_id"], []).append(row)
    kept = {r["case_id"] for r in dataset.build_records(events)}
    dismissed = next(c for c, rows in cases.items()
                     if rows[0]["dismissal"] not in ("NIL", "") and len(rows) > 1)
    never_sent = next(c for c, rows in cases.items()
                      if all(r["activity"] != dataset.SEND for r in rows))
    paid_first = next(c for c, rows in cases.items()
                      if [r["activity"] for r in rows][:3] == [dataset.CREATE, dataset.PAYMENT,
                                                               dataset.SEND])
    assert not {dismissed, never_sent, paid_first} & kept


def test_split_follows_time_and_is_disjoint(records):
    train, val, test = dataset.split(records)
    assert {r["year"] for r in train} <= set(range(2000, 2008))
    assert {r["year"] for r in val} == {2008} and {r["year"] for r in test} == {2009}
    ids = [r["case_id"] for p in (train, val, test) for r in p]
    assert len(ids) == len(set(ids))


def test_rule_shows_its_reason(records):
    score, reasons = baseline.explain(records[0])
    assert score == records[0]["amount"] and reasons[0].startswith("amount ")
    assert baseline.score(records[:3]) == [r["amount"] for r in records[:3]]


def test_scaler_uses_train_statistics_only(records):
    train, _, _ = dataset.split(records)
    m = LogisticModel(epochs=1).fit(train)
    assert abs(m.mean[3] - sum(r["days_to_send"] for r in train) / len(train)) < 1e-6
    assert all(0.0 < p < 1.0 for p in m.score(train[:50]))


def test_metrics_on_known_values():
    assert evaluate.auc([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) == 0.75
    assert evaluate.auc([0, 1], [0.5, 0.5]) == 0.5
    with pytest.raises(ValueError):
        evaluate.auc([1, 1], [0.1, 0.2])
    assert evaluate.top_share([1, 0, 1, 0], [0.9, 0.8, 0.1, 0.2], ["a", "b", "c", "d"], 0.5) == 0.5


def test_end_to_end_is_deterministic_and_keeps_a_person_in_charge(records, result):
    assert result == evaluate.run(records=records, n_boot=10, epochs=15)
    assert result["human_review_required"] is True
    assert result["selected"] in ("logistic_model", "amount_rule (baseline)")
    low, high = result["auc_difference_ci95"]
    assert low <= high


def test_main_prints_json(monkeypatch, capsys):
    monkeypatch.setattr(evaluate, "run", lambda path: {"selected": "x", "path": str(path)})
    monkeypatch.setattr(sys, "argv", ["evaluate"])
    evaluate.main()
    assert json.loads(capsys.readouterr().out)["selected"] == "x"
