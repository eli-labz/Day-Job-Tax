import pytest

from allocation_engine import Actor, AllocationPlan, FrozenPlanError, Task, agent_labor_share


def whitepaper_plan() -> AllocationPlan:
    plan = AllocationPlan()
    plan.add(Task("T1", "Update schedule", 20, Actor.AGENT))
    plan.add(Task("T2", "Review risks", 15, Actor.HUMAN))
    plan.add(Task("T3", "Draft status report", 10, Actor.AGENT))
    plan.add(Task("T4", "Approve decisions", 15, Actor.HUMAN))
    plan.freeze()
    for tid, q in [("T1", 1.0), ("T2", 1.0), ("T3", 0.5), ("T4", 1.0)]:
        plan.record_quality(tid, q)
    return plan


def test_whitepaper_attribution_example():
    r = whitepaper_plan().report()
    assert r.total_weight == 60
    assert r.planned_agent_percent == pytest.approx(50.0)
    assert r.verified_agent_percent == pytest.approx(41.6667, rel=1e-4)
    assert r.verified_human_percent == pytest.approx(50.0)
    assert r.uncredited_percent == pytest.approx(8.3333, rel=1e-4)
    assert not r.within_tolerance


def test_agent_labor_share_formula():
    assert agent_labor_share(whitepaper_plan().tasks) == pytest.approx(25 / 60 * 100)


def test_frozen_plan_rejects_new_tasks():
    plan = whitepaper_plan()
    with pytest.raises(FrozenPlanError):
        plan.add(Task("T5", "Extra", 5, Actor.AGENT))


def test_revision_requires_reason_and_is_recorded():
    plan = whitepaper_plan()
    with pytest.raises(ValueError):
        plan.revise("T1", 25, "  ")
    plan.revise("T1", 25, "scope change approved by operator")
    assert plan.revisions[0].old_weight == 20 and plan.revisions[0].new_weight == 25


def test_unverified_tasks_get_no_credit():
    plan = AllocationPlan()
    plan.add(Task("A", "agent task", 30, Actor.AGENT))
    plan.add(Task("H", "human task", 30, Actor.HUMAN))
    r = plan.report()
    assert r.verified_agent_percent == 0
    assert set(r.unverified_task_ids) == {"A", "H"}


def test_invalid_inputs():
    with pytest.raises(ValueError):
        Task("X", "bad", 0, Actor.AGENT)
    with pytest.raises(ValueError):
        Task("X", "bad", 5, Actor.AGENT, quality=1.5)
