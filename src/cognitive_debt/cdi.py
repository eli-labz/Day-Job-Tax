"""Experimental Cognitive Debt Index (white paper p.16).

    CDI = sum(weight * dimension_score), dimension scores normalized 0..100.

Lower is better. This is NOT a clinical or validated instrument. Missing
evidence produces an unavailable score (``None``), never zero debt.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Optional

DIMENSION_WEIGHTS: dict[str, float] = {
    "situational_awareness_loss": 0.25,
    "independent_execution_loss": 0.25,
    "unnecessary_dependency": 0.20,
    "unverified_assumptions": 0.15,
    "knowledge_retention_deficit": 0.15,
}

CDI_TARGET = 20.0  # proposed engineering gate: CDI <= 20/100


@dataclass(frozen=True)
class CDIResult:
    score: Optional[float]
    missing: tuple[str, ...]
    meets_target: Optional[bool]


def cognitive_debt_index(scores: Mapping[str, Optional[float]]) -> CDIResult:
    unknown = set(scores) - set(DIMENSION_WEIGHTS)
    if unknown:
        raise KeyError(f"unknown CDI dimensions: {sorted(unknown)}")
    missing = tuple(d for d in DIMENSION_WEIGHTS if scores.get(d) is None)
    if missing:
        return CDIResult(score=None, missing=missing, meets_target=None)
    for d, v in scores.items():
        if not 0.0 <= v <= 100.0:
            raise ValueError(f"{d} must be in [0, 100]")
    score = sum(DIMENSION_WEIGHTS[d] * scores[d] for d in DIMENSION_WEIGHTS)
    return CDIResult(score=score, missing=(), meets_target=score <= CDI_TARGET)
