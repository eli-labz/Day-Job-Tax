"""Allocation engine: frozen task weights and verified attribution.

Implements weighted attribution from the white paper (p.6):

    AL = 100 * sum(w_i * a_i * q_i) / sum(w_i)

where w is the frozen human-equivalent workload (minutes), a is the agent
ownership indicator and q is verified completion/quality in [0, 1].

Allocation contract (p.5):
  * Weights are frozen before execution; scope changes require a recorded revision.
  * Deviations from the target split are reported, never hidden by re-weighting.
  * A planned allocation is not proof of a completed contribution.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Optional


class Actor(str, Enum):
    HUMAN = "human"
    AGENT = "agent"


class FrozenPlanError(RuntimeError):
    """Raised when a frozen plan is mutated without a recorded revision."""


@dataclass
class Task:
    task_id: str
    description: str
    weight_minutes: float
    actor: Actor
    quality: Optional[float] = None   # None = not yet verified
    depends_on: tuple[str, ...] = ()
    weight_source: str = "estimate"   # "measured" | "estimate"

    def __post_init__(self) -> None:
        if self.weight_minutes <= 0:
            raise ValueError("weight_minutes must be positive")
        if self.quality is not None and not 0.0 <= self.quality <= 1.0:
            raise ValueError("quality must be in [0, 1]")


@dataclass(frozen=True)
class Revision:
    reason: str
    task_id: str
    old_weight: float
    new_weight: float


@dataclass(frozen=True)
class AttributionReport:
    total_weight: float
    planned_agent_percent: float
    planned_human_percent: float
    verified_agent_percent: float
    verified_human_percent: float
    uncredited_percent: float
    unverified_task_ids: tuple[str, ...]
    deviation_from_target: float     # verified agent % minus target %
    within_tolerance: bool


@dataclass
class AllocationPlan:
    tasks: list[Task] = field(default_factory=list)
    target_agent_percent: float = 50.0
    tolerance_pp: float = 2.0
    frozen: bool = False
    revisions: list[Revision] = field(default_factory=list)

    # -- construction -------------------------------------------------
    def add(self, task: Task) -> None:
        if self.frozen:
            raise FrozenPlanError("plan is frozen; use revise() to change scope")
        if any(t.task_id == task.task_id for t in self.tasks):
            raise ValueError(f"duplicate task_id {task.task_id!r}")
        self.tasks.append(task)

    def freeze(self) -> None:
        self.frozen = True

    def revise(self, task_id: str, new_weight: float, reason: str) -> None:
        if not reason.strip():
            raise ValueError("a revision requires a reason")
        task = self._get(task_id)
        self.revisions.append(Revision(reason, task_id, task.weight_minutes, new_weight))
        task.weight_minutes = new_weight

    def record_quality(self, task_id: str, quality: float) -> None:
        """Record verified completion/quality for a task (0..1)."""
        task = self._get(task_id)
        if not 0.0 <= quality <= 1.0:
            raise ValueError("quality must be in [0, 1]")
        task.quality = quality

    def _get(self, task_id: str) -> Task:
        for t in self.tasks:
            if t.task_id == task_id:
                return t
        raise KeyError(task_id)

    # -- reporting ----------------------------------------------------
    def report(self) -> AttributionReport:
        if not self.tasks:
            raise ValueError("plan has no tasks")
        total = sum(t.weight_minutes for t in self.tasks)

        def pct(tasks: Iterable[Task], verified: bool) -> float:
            s = 0.0
            for t in tasks:
                q = (t.quality or 0.0) if verified else 1.0
                s += t.weight_minutes * q
            return 100.0 * s / total

        agent = [t for t in self.tasks if t.actor is Actor.AGENT]
        human = [t for t in self.tasks if t.actor is Actor.HUMAN]
        v_agent = pct(agent, True)
        v_human = pct(human, True)
        deviation = v_agent - self.target_agent_percent
        return AttributionReport(
            total_weight=total,
            planned_agent_percent=pct(agent, False),
            planned_human_percent=pct(human, False),
            verified_agent_percent=v_agent,
            verified_human_percent=v_human,
            uncredited_percent=100.0 - v_agent - v_human,
            unverified_task_ids=tuple(t.task_id for t in self.tasks if t.quality is None),
            deviation_from_target=deviation,
            within_tolerance=abs(deviation) <= self.tolerance_pp,
        )


def agent_labor_share(tasks: Iterable[Task]) -> float:
    """AL = 100 * sum(w*a*q) / sum(w). Unverified tasks count as q = 0."""
    tasks = list(tasks)
    total = sum(t.weight_minutes for t in tasks)
    if total <= 0:
        raise ValueError("total weight must be positive")
    credited = sum(t.weight_minutes * (t.quality or 0.0)
                   for t in tasks if t.actor is Actor.AGENT)
    return 100.0 * credited / total
