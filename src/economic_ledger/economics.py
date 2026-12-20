"""Economic value model (white paper p.8).

    Net modeled value = recovered human hours * hourly labor cost - agent operating cost

Outputs are modeled scenarios, not observed savings. A recovered hour is
capacity, not necessarily cash.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EconomicAssumptions:
    baseline_hours: float = 8.0
    human_execution_hours: float = 4.0
    hourly_labor_cost: float = 60.0
    agent_operating_cost_per_day: float = 10.0
    working_days_per_year: int = 250


def recovered_hours(a: EconomicAssumptions, overhead_minutes: float) -> float:
    return a.baseline_hours - a.human_execution_hours - overhead_minutes / 60.0


def net_daily_value(a: EconomicAssumptions, overhead_minutes: float) -> float:
    return recovered_hours(a, overhead_minutes) * a.hourly_labor_cost - a.agent_operating_cost_per_day


def annual_value(a: EconomicAssumptions, overhead_minutes: float) -> float:
    return net_daily_value(a, overhead_minutes) * a.working_days_per_year


def financial_break_even_overhead(a: EconomicAssumptions) -> float:
    """Overhead minutes at which net daily value reaches zero."""
    slack_hours = a.baseline_hours - a.human_execution_hours
    return (slack_hours - a.agent_operating_cost_per_day / a.hourly_labor_cost) * 60.0


def sensitivity_table(a: EconomicAssumptions, overheads=(0, 24, 60, 120, 240)) -> list[dict]:
    return [
        {
            "overhead_min": m,
            "net_daily_value": round(net_daily_value(a, m), 2),
            "annual_value": round(annual_value(a, m), 2),
        }
        for m in overheads
    ]
