"""Day Job Tax (DJT) metric.

Implements the equations from the white paper (p.7):

    DJT = 100 * (T_h + T_c + T_v + T_r) / T_0
    Human labor recovered (%) = 100 - DJT
    Recovered hours = [T_0 - (T_h + T_c + T_v + T_r)] / 60

All times are in minutes. Human time categories must be non-overlapping.
Agent execution time (T_a) is recorded but never enters the DJT numerator.

Rules from the paper that this module enforces:
  * A zero or missing baseline makes DJT undefined (raises ``UndefinedDJTError``).
  * Sessions with unfinished deliverables are flagged, not silently scored.
  * Negative recovery and DJT above 100% are NOT clamped.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


class UndefinedDJTError(ValueError):
    """Raised when the human-only baseline is zero or missing."""


@dataclass(frozen=True)
class SessionTimes:
    """Active time per category for one collaboration session (minutes)."""

    baseline: Optional[float]          # T_0: human-only baseline
    human_execution: float = 0.0       # T_h
    coordination: float = 0.0          # T_c (includes prompting & context switching)
    verification: float = 0.0          # T_v
    correction: float = 0.0            # T_r
    agent_execution: float = 0.0       # T_a (recorded separately, not in DJT)
    deliverables_complete: bool = True

    def __post_init__(self) -> None:
        for name in ("human_execution", "coordination", "verification",
                     "correction", "agent_execution"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must be non-negative")

    @property
    def human_total(self) -> float:
        return self.human_execution + self.coordination + self.verification + self.correction

    @property
    def human_overhead(self) -> float:
        """Coordination + verification + correction."""
        return self.coordination + self.verification + self.correction


@dataclass(frozen=True)
class DJTResult:
    djt_percent: float
    labor_recovered_percent: float
    recovered_hours: float
    flags: tuple[str, ...] = field(default_factory=tuple)

    @property
    def valid(self) -> bool:
        return not self.flags


def day_job_tax(times: SessionTimes) -> DJTResult:
    """Compute the Day Job Tax for a session. Does not clamp results."""
    if times.baseline is None or times.baseline <= 0:
        raise UndefinedDJTError("DJT is undefined for a zero or missing baseline")

    djt = 100.0 * times.human_total / times.baseline
    flags: list[str] = []
    if not times.deliverables_complete:
        flags.append("INCOMPLETE_DELIVERABLES")
    if djt > 100.0:
        flags.append("DJT_ABOVE_100")

    return DJTResult(
        djt_percent=djt,
        labor_recovered_percent=100.0 - djt,
        recovered_hours=(times.baseline - times.human_total) / 60.0,
        flags=tuple(flags),
    )


def overhead_budget(baseline: float, human_execution: float, target_djt: float = 55.0) -> float:
    """Minutes of human overhead allowed before exceeding ``target_djt``.

    White paper example: baseline 480, execution 240, target 55% -> 24 minutes.
    """
    if baseline <= 0:
        raise UndefinedDJTError("baseline must be positive")
    return target_djt / 100.0 * baseline - human_execution
