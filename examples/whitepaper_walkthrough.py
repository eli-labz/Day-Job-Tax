"""Reproduce the white paper's worked examples end to end.

    python examples/whitepaper_walkthrough.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from allocation_engine import Actor, AllocationPlan, Task  # noqa: E402
from cognitive_debt import cognitive_debt_index  # noqa: E402
from day_job_tax import SessionTimes, day_job_tax, overhead_budget  # noqa: E402
from economic_ledger import EconomicAssumptions, financial_break_even_overhead, sensitivity_table  # noqa: E402


def main() -> None:
    print("== Weighted attribution (p.6) ==")
    plan = AllocationPlan()
    for tid, desc, w, actor in [
        ("T1", "Update schedule", 20, Actor.AGENT),
        ("T2", "Review risks", 15, Actor.HUMAN),
        ("T3", "Draft status report", 10, Actor.AGENT),
        ("T4", "Approve decisions", 15, Actor.HUMAN),
    ]:
        plan.add(Task(tid, desc, w, actor))
    plan.freeze()
    for t, q in zip(plan.tasks, [1.0, 1.0, 0.5, 1.0]):
        plan.record_quality(t.task_id, q)
    r = plan.report()
    print(f"planned agent {r.planned_agent_percent:.2f}% | verified agent "
          f"{r.verified_agent_percent:.2f}% | human {r.verified_human_percent:.2f}% | "
          f"uncredited {r.uncredited_percent:.2f}%")

    print("\n== Day Job Tax (p.7) ==")
    print(f"overhead budget for 55% target: {overhead_budget(480, 240):.0f} min")
    for m in (0, 24, 30, 60, 120, 240):
        d = day_job_tax(SessionTimes(480, 240, coordination=m))
        print(f"overhead {m:>3} min -> DJT {d.djt_percent:6.2f}%  recovered {d.labor_recovered_percent:6.2f}%")

    print("\n== Economics (p.8) — modeled, not observed ==")
    a = EconomicAssumptions()
    for row in sensitivity_table(a):
        print(f"overhead {row['overhead_min']:>3} min -> ${row['net_daily_value']:>7.2f}/day  "
              f"${row['annual_value']:>10,.2f}/yr")
    print(f"financial break-even: {financial_break_even_overhead(a):.0f} min overhead")

    print("\n== IT PM case (p.9) ==")
    case = json.loads((ROOT / "datasets" / "it_pm_case.json").read_text())
    h = sum(x["human_min"] for x in case["activities"])
    g = sum(x["agent_min"] for x in case["activities"])
    print(f"human {h} min / agent-equivalent {g} min of {case['baseline_minutes']} baseline")

    print("\n== Experimental CDI (p.16) ==")
    print(cognitive_debt_index({"situational_awareness_loss": 15}))


if __name__ == "__main__":
    main()
