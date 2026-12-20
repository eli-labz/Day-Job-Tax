"""BrainSimII cognitive-state adapter (interface only).

STATUS: BLOCKED — BrainSimII's local interfaces have not been inspected
(white paper p.12, p.20). This module defines the contract and an in-memory
reference implementation for tests. It does NOT claim a working BrainSimII
integration. Operational memory, cognitive state and model weights are
separate artifacts; updating state here is not training a model.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional

STATE_DOMAINS = ("objective", "working_context", "coordination", "evaluation", "experience")


class UnsupportedInterface(NotImplementedError):
    """Raised for capabilities the target cognitive system does not expose."""


@dataclass
class CognitiveState:
    objective: dict[str, Any] = field(default_factory=dict)        # session_id, goal, scope
    working_context: dict[str, Any] = field(default_factory=dict)  # active task, deps, app state
    coordination: dict[str, Any] = field(default_factory=dict)     # desktop owner, pending handoff
    evaluation: dict[str, Any] = field(default_factory=dict)       # verified share, DJT, uncertainty
    experience: dict[str, Any] = field(default_factory=dict)       # findings, failure patterns
    version: int = 0


class CognitiveAdapter(ABC):
    @abstractmethod
    def read(self) -> CognitiveState: ...

    @abstractmethod
    def update(self, domain: str, values: dict[str, Any], expected_version: int) -> int:
        """Optimistic-concurrency update; returns the new version. Stale writes raise."""


class StaleStateError(RuntimeError):
    pass


class InMemoryCognitiveAdapter(CognitiveAdapter):
    """Reference implementation used by tests and as an external state service."""

    def __init__(self) -> None:
        self._state = CognitiveState()

    def read(self) -> CognitiveState:
        return self._state

    def update(self, domain: str, values: dict[str, Any], expected_version: int) -> int:
        if domain not in STATE_DOMAINS:
            raise UnsupportedInterface(domain)
        if expected_version != self._state.version:
            raise StaleStateError(f"expected v{expected_version}, at v{self._state.version}")
        getattr(self._state, domain).update(values)
        self._state.version += 1
        return self._state.version


class BrainSimIIAdapter(CognitiveAdapter):
    """Placeholder. Implement after inspecting the local BrainSimII install."""

    def __init__(self, endpoint: Optional[str] = None) -> None:
        self.endpoint = endpoint

    def read(self) -> CognitiveState:
        raise UnsupportedInterface("BrainSimII interfaces not yet inspected — see docs/architecture.md")

    def update(self, domain: str, values: dict[str, Any], expected_version: int) -> int:
        raise UnsupportedInterface("BrainSimII interfaces not yet inspected — see docs/architecture.md")
