"""Agent-driven autoresearch: bounded, reproducible experiment records (white paper p.13).

Lifecycle: observe -> hypothesize -> candidate -> run -> evaluate -> decide -> retain.
Candidates are evaluated in isolation against a frozen baseline. Any failed
mandatory gate (authorization, quality) forces rejection regardless of other
metrics. Production promotion is out of scope here and requires human approval.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional


class Decision(str, Enum):
    PENDING = "pending"
    ACCEPT = "accept"
    REJECT = "reject"


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class Budget:
    max_compute_minutes: float
    max_cost_usd: float
    used_compute_minutes: float = 0.0
    used_cost_usd: float = 0.0

    def charge(self, minutes: float = 0.0, cost: float = 0.0) -> None:
        if (self.used_compute_minutes + minutes > self.max_compute_minutes
                or self.used_cost_usd + cost > self.max_cost_usd):
            raise BudgetExceeded("experiment budget exhausted — stop")
        self.used_compute_minutes += minutes
        self.used_cost_usd += cost


@dataclass
class Experiment:
    experiment_id: str
    deficiency_evidence: str
    hypothesis: str
    prediction: str
    candidate_ref: str
    baseline_ref: str
    config: dict
    budget: Budget
    baseline_metrics: dict = field(default_factory=dict)
    candidate_metrics: dict = field(default_factory=dict)
    mandatory_gates: dict[str, bool] = field(default_factory=dict)
    decision: Decision = Decision.PENDING
    rationale: str = ""
    rollback_ref: str = ""

    def decide(self, improved: bool, rationale: str) -> Decision:
        if not self.candidate_metrics:
            raise ValueError("no candidate metrics recorded")
        failed = [g for g, ok in self.mandatory_gates.items() if not ok]
        if failed:
            self.decision = Decision.REJECT
            self.rationale = f"mandatory gate(s) failed: {', '.join(failed)}. {rationale}"
        else:
            self.decision = Decision.ACCEPT if improved else Decision.REJECT
            self.rationale = rationale
        return self.decision

    def save(self, directory: Path) -> Path:
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{self.experiment_id}.json"
        path.write_text(json.dumps(asdict(self), indent=2, default=lambda o: o.value))
        return path

    @classmethod
    def load(cls, path: Path) -> "Experiment":
        raw = json.loads(Path(path).read_text())
        raw["budget"] = Budget(**raw["budget"])
        raw["decision"] = Decision(raw["decision"])
        return cls(**raw)
