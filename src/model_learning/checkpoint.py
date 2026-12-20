"""Checkpoint manifests and promotion gate (white paper p.14).

Original weights are preserved. A candidate is promotable only when it
improves predefined criteria, has no unacceptable regression, passes runtime
compatibility, and passes every mandatory permission/verification gate — an
improved economic score alone is never sufficient.

If no supported training pathway exists, record a blocker instead of labelling
configuration or memory changes as weight updates.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


def file_sha256(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


@dataclass
class CheckpointManifest:
    base_model_hash: str
    candidate_hash: Optional[str]
    dataset_hash: str
    experiment_id: str
    training_method: str                 # e.g. "sft", "lora", "none"
    settings: dict = field(default_factory=dict)
    baseline_metrics: dict = field(default_factory=dict)
    candidate_metrics: dict = field(default_factory=dict)
    regressions: list[str] = field(default_factory=list)
    runtime_compatible: bool = False
    mandatory_gates: dict[str, bool] = field(default_factory=dict)
    rollback_ref: str = ""
    blocker: Optional[str] = None        # set when no training pathway exists


@dataclass(frozen=True)
class PromotionDecision:
    promote: bool
    reasons: tuple[str, ...]


def evaluate_promotion(m: CheckpointManifest, criteria: dict[str, str]) -> PromotionDecision:
    """``criteria`` maps metric name -> "higher" | "lower" (which direction is better)."""
    reasons: list[str] = []
    if m.blocker:
        reasons.append(f"blocked: {m.blocker}")
    if not m.candidate_hash:
        reasons.append("no candidate checkpoint")
    if m.candidate_hash and m.candidate_hash == m.base_model_hash:
        reasons.append("candidate identical to base (no weight update)")
    if not m.rollback_ref:
        reasons.append("missing rollback reference")
    if not m.runtime_compatible:
        reasons.append("runtime compatibility not confirmed")
    if m.regressions:
        reasons.append(f"regressions: {', '.join(m.regressions)}")
    failed = [g for g, ok in m.mandatory_gates.items() if not ok]
    if failed:
        reasons.append(f"mandatory gate(s) failed: {', '.join(failed)}")
    for metric, direction in criteria.items():
        b, c = m.baseline_metrics.get(metric), m.candidate_metrics.get(metric)
        if b is None or c is None:
            reasons.append(f"{metric}: missing measurement")
        elif (direction == "higher" and c <= b) or (direction == "lower" and c >= b):
            reasons.append(f"{metric}: no improvement ({b} -> {c})")
    return PromotionDecision(promote=not reasons, reasons=tuple(reasons))
