"""Allocation engine: frozen human/agent task weights and verified attribution."""

from .allocation import (
    Actor,
    AllocationPlan,
    AttributionReport,
    FrozenPlanError,
    Revision,
    Task,
    agent_labor_share,
)

__all__ = [
    "Actor",
    "AllocationPlan",
    "AttributionReport",
    "FrozenPlanError",
    "Revision",
    "Task",
    "agent_labor_share",
]
