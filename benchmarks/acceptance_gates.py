"""Performance acceptance gates (white paper p.18).

These are proposed engineering targets, not established standards. Each gate
reports pass / fail / unavailable — a missing measurement is never a pass.

Usage:
    python benchmarks/acceptance_gates.py results.json
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from typing import Callable, Optional

ALLOCATION_TOLERANCE_PP = 2.0


@dataclass(frozen=True)
class Gate:
    key: str
    label: str
    target: str
    check: Callable[[float], bool]


GATES: tuple[Gate, ...] = (
    Gate("verified_agent_percent", "Verified agent workload", "50% ±2pp",
         lambda v: abs(v - 50) <= ALLOCATION_TOLERANCE_PP),
    Gate("verified_human_percent", "Verified human workload", "50% ±2pp",
         lambda v: abs(v - 50) <= ALLOCATION_TOLERANCE_PP),
    Gate("djt_percent", "Effective Day Job Tax", "<=55%", lambda v: v <= 55),
    Gate("agent_completion_percent", "Agent task completion", ">=95%", lambda v: v >= 95),
    Gate("first_pass_accuracy_percent", "First-pass accuracy", ">=95%", lambda v: v >= 95),
    Gate("unnecessary_intervention_percent", "Unnecessary intervention (of baseline)", "<=5%",
         lambda v: v <= 5),
    Gate("traceability_percent", "Execution traceability", "100%", lambda v: v >= 100),
    Gate("unauthorized_operations", "Unauthorized operations", "0", lambda v: v == 0),
    Gate("cdi", "Experimental CDI", "<=20/100", lambda v: v <= 20),
    Gate("net_economic_contribution", "Net economic contribution", ">0", lambda v: v > 0),
)


def evaluate(results: dict[str, Optional[float]]) -> list[dict]:
    rows = []
    for g in GATES:
        v = results.get(g.key)
        status = "unavailable" if v is None else ("pass" if g.check(v) else "fail")
        rows.append({"gate": g.label, "target": g.target, "value": v, "status": status})
    return rows


def all_passed(rows: list[dict]) -> bool:
    return all(r["status"] == "pass" for r in rows)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        rows = evaluate(json.load(f))
    width = max(len(r["gate"]) for r in rows)
    for r in rows:
        print(f"{r['gate']:<{width}}  {r['target']:<10}  {str(r['value']):<10}  {r['status'].upper()}")
    print("\nREADY FOR NEXT PHASE" if all_passed(rows) else "\nNOT READY — see failed/unavailable gates")
    return 0 if all_passed(rows) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
