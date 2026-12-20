import pytest

from cognitive_debt import DIMENSION_WEIGHTS, cognitive_debt_index


def test_weights_sum_to_one():
    assert sum(DIMENSION_WEIGHTS.values()) == pytest.approx(1.0)


def test_weighted_score():
    scores = dict(situational_awareness_loss=20, independent_execution_loss=20,
                  unnecessary_dependency=10, unverified_assumptions=30,
                  knowledge_retention_deficit=10)
    r = cognitive_debt_index(scores)
    assert r.score == pytest.approx(0.25 * 20 + 0.25 * 20 + 0.2 * 10 + 0.15 * 30 + 0.15 * 10)
    assert r.meets_target is True


def test_missing_evidence_is_unavailable_not_zero():
    r = cognitive_debt_index({"situational_awareness_loss": 0})
    assert r.score is None and r.meets_target is None
    assert "independent_execution_loss" in r.missing


def test_rejects_out_of_range_and_unknown():
    full = {d: 0 for d in DIMENSION_WEIGHTS}
    with pytest.raises(ValueError):
        cognitive_debt_index({**full, "unverified_assumptions": 120})
    with pytest.raises(KeyError):
        cognitive_debt_index({**full, "mood": 5})
