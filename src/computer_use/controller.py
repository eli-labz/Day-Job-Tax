"""Computer-Use controller: desktop ownership lease + handoff state machine.

Implements the states and rules from the white paper (p.10):

    Idle -> Human control | Agent control
    Agent control -> Handoff pending -> Verification | Human control
    Any -> Paused/recovery -> (revalidate) -> Idle

Rules:
  * Exclusive control lease; human-priority interruption.
  * On resumption, application state must be revalidated.
  * Success is never inferred from a click: every action records an observed
    postcondition. Real GUI drivers plug in via the ``GuiDriver`` protocol.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Callable, Optional, Protocol


class DesktopState(str, Enum):
    IDLE = "idle"
    HUMAN_CONTROL = "human_control"
    AGENT_CONTROL = "agent_control"
    HANDOFF_PENDING = "handoff_pending"
    VERIFICATION = "verification"
    PAUSED_RECOVERY = "paused_recovery"


ALLOWED: dict[DesktopState, set[DesktopState]] = {
    DesktopState.IDLE: {DesktopState.HUMAN_CONTROL, DesktopState.AGENT_CONTROL},
    DesktopState.HUMAN_CONTROL: {DesktopState.IDLE, DesktopState.HANDOFF_PENDING},
    DesktopState.AGENT_CONTROL: {DesktopState.HANDOFF_PENDING, DesktopState.VERIFICATION},
    DesktopState.HANDOFF_PENDING: {DesktopState.HUMAN_CONTROL, DesktopState.AGENT_CONTROL,
                                   DesktopState.VERIFICATION, DesktopState.IDLE},
    DesktopState.VERIFICATION: {DesktopState.IDLE, DesktopState.HANDOFF_PENDING},
    DesktopState.PAUSED_RECOVERY: {DesktopState.IDLE},
}


class IllegalTransition(RuntimeError):
    pass


class GuiDriver(Protocol):
    """Adapter for a real Computer-Use backend (not included)."""

    def observe(self, application: str) -> dict: ...
    def act(self, application: str, action: str, params: dict) -> None: ...


@dataclass(frozen=True)
class ActionRecord:
    task_id: str
    actor: str
    action_type: str
    application: str
    timestamp: str
    result: str                      # "verified" | "failed" | "unverified"
    evidence_ref: str = ""


@dataclass
class DesktopController:
    driver: Optional[GuiDriver] = None
    state: DesktopState = DesktopState.IDLE
    needs_revalidation: bool = False
    log: list[ActionRecord] = field(default_factory=list)
    transitions: list[tuple[DesktopState, DesktopState, str]] = field(default_factory=list)

    def _go(self, new: DesktopState, reason: str) -> None:
        if new is not DesktopState.PAUSED_RECOVERY and new not in ALLOWED[self.state]:
            raise IllegalTransition(f"{self.state.value} -> {new.value}")
        self.transitions.append((self.state, new, reason))
        self.state = new

    # -- lease management --------------------------------------------
    def acquire_agent(self) -> None:
        if self.needs_revalidation:
            raise IllegalTransition("revalidate application state before resuming")
        self._go(DesktopState.AGENT_CONTROL, "agent lease")

    def acquire_human(self) -> None:
        self._go(DesktopState.HUMAN_CONTROL, "human lease")

    def human_interrupt(self) -> None:
        """Human priority: always succeeds, stops agent input immediately."""
        self.transitions.append((self.state, DesktopState.HUMAN_CONTROL, "human interrupt"))
        self.state = DesktopState.HUMAN_CONTROL
        self.needs_revalidation = True

    def request_handoff(self) -> None:
        self._go(DesktopState.HANDOFF_PENDING, "handoff requested")

    def begin_verification(self) -> None:
        self._go(DesktopState.VERIFICATION, "verify postconditions")

    def release(self) -> None:
        self._go(DesktopState.IDLE, "release")

    def pause(self, reason: str) -> None:
        self._go(DesktopState.PAUSED_RECOVERY, reason)
        self.needs_revalidation = True

    def revalidate(self, check: Callable[[], bool]) -> bool:
        ok = bool(check())
        if ok:
            self.needs_revalidation = False
            if self.state is DesktopState.PAUSED_RECOVERY:
                self._go(DesktopState.IDLE, "revalidated")
        return ok

    # -- execution ----------------------------------------------------
    def execute(self, task_id: str, application: str, action: str, params: dict,
                precondition: Callable[[dict], bool],
                postcondition: Callable[[dict], bool],
                evidence_ref: str = "") -> ActionRecord:
        """Observe -> check precondition -> act -> observe -> check postcondition."""
        if self.state is not DesktopState.AGENT_CONTROL:
            raise IllegalTransition("agent does not hold the desktop lease")
        if self.driver is None:
            raise RuntimeError("no GuiDriver configured")
        before = self.driver.observe(application)
        if not precondition(before):
            self.pause("precondition failed")
            return self._record(task_id, action, application, "failed", evidence_ref)
        self.driver.act(application, action, params)
        after = self.driver.observe(application)
        result = "verified" if postcondition(after) else "failed"
        if result == "failed":
            self.pause("postcondition failed")
        return self._record(task_id, action, application, result, evidence_ref)

    def _record(self, task_id, action, application, result, evidence_ref) -> ActionRecord:
        rec = ActionRecord(task_id, "agent", action, application,
                           datetime.now(timezone.utc).isoformat(), result, evidence_ref)
        self.log.append(rec)
        return rec
