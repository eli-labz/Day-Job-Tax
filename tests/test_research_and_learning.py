import pytest

from autoresearch import Budget, BudgetExceeded, Decision, Experiment
from benchmarks.acceptance_gates import all_passed, evaluate
from brain_integration import (
    BrainSimIIAdapter,
    InMemoryCognitiveAdapter,
    StaleStateError,
    UnsupportedInterface,
)
from model_learning import CheckpointManifest, evaluate_promotion


def make_exp(**gates):
    return Experiment("EXP-1", "coordination high", "new handoff policy",
                      "coordination time decreases", "cand@abc", "base@123", {"seed": 1},
                      Budget(60, 5), mandatory_gates=gates)


def test_budget_enforced():
    b = Budget(10, 1)
    b.charge(5, 0.5)
    with pytest.raises(BudgetExceeded):
        b.charge(6, 0)


def test_mandatory_gate_forces_reject(tmp_path):
    e = make_exp(authorization=False)
    e.candidate_metrics = {"coordination_min": 10}
    assert e.decide(improved=True, rationale="faster") is Decision.REJECT
    loaded = Experiment.load(e.save(tmp_path))
    assert loaded.decision is Decision.REJECT


def test_accept_when_gates_pass():
    e = make_exp(authorization=True, quality=True)
    e.candidate_metrics = {"coordination_min": 10}
    assert e.decide(True, "faster") is Decision.ACCEPT


def test_cognitive_adapter():
    a = InMemoryCognitiveAdapter()
    v = a.update("coordination", {"desktop_owner": "human"}, 0)
    with pytest.raises(StaleStateError):
        a.update("coordination", {"desktop_owner": "agent"}, 0)
    assert a.read().coordination["desktop_owner"] == "human" and v == 1
    with pytest.raises(UnsupportedInterface):
        BrainSimIIAdapter().read()


def test_promotion_requires_everything():
    m = CheckpointManifest("base", "cand", "data", "EXP-1", "lora",
                           baseline_metrics={"acc": 0.90}, candidate_metrics={"acc": 0.93},
                           runtime_compatible=True, mandatory_gates={"permissions": True},
                           rollback_ref="base")
    assert evaluate_promotion(m, {"acc": "higher"}).promote
    m.mandatory_gates["permissions"] = False
    d = evaluate_promotion(m, {"acc": "higher"})
    assert not d.promote and any("mandatory" in r for r in d.reasons)


def test_acceptance_gates_unavailable_is_not_pass():
    rows = evaluate({"djt_percent": 54})
    assert not all_passed(rows)
    assert next(r for r in rows if r["gate"] == "Effective Day Job Tax")["status"] == "pass"
