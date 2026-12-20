"""Append-only, tamper-evident economic ledger (white paper p.15).

Each entry is hash-chained to the previous one. Events are deduplicated by
``event_id`` so the same work cannot be attributed twice (idempotent handling).
Values are labelled measured / estimated / unavailable — missing data is never
silently treated as zero.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path
from typing import Iterator, Optional


class Status(str, Enum):
    COMPLETED = "completed"
    FAILED = "failed"
    PENDING = "pending"
    UNKNOWN = "unknown"


class ValueKind(str, Enum):
    MEASURED = "measured"
    ESTIMATED = "estimated"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class LedgerEvent:
    # Identity
    event_id: str
    session_id: str
    task_id: str
    actor: str                       # "human" | "agent"
    objective: str
    # Baseline
    baseline_weight_min: Optional[float]
    baseline_source: ValueKind
    # Execution
    active_human_min: float = 0.0
    agent_runtime_min: float = 0.0
    handoffs: int = 0
    # Verification
    quality: Optional[float] = None
    postcondition: str = ""
    evidence_ref: str = ""           # redacted reference only; never raw credentials
    # Economics
    overhead_min: float = 0.0
    operating_cost: float = 0.0
    # Status
    status: Status = Status.UNKNOWN
    timestamp: str = ""


@dataclass
class _Entry:
    event: dict
    prev_hash: str
    hash: str


class DuplicateEventError(ValueError):
    pass


class EconomicLedger:
    GENESIS = "0" * 64

    def __init__(self, path: Optional[Path] = None) -> None:
        self._entries: list[_Entry] = []
        self._ids: set[str] = set()
        self.path = Path(path) if path else None
        if self.path and self.path.exists():
            self._load()

    @staticmethod
    def _digest(prev_hash: str, event: dict) -> str:
        payload = prev_hash + json.dumps(event, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode()).hexdigest()

    def append(self, event: LedgerEvent, *, ignore_duplicates: bool = False) -> bool:
        if event.event_id in self._ids:
            if ignore_duplicates:
                return False
            raise DuplicateEventError(event.event_id)
        data = json.loads(json.dumps(asdict(event), default=lambda o: o.value))
        prev = self._entries[-1].hash if self._entries else self.GENESIS
        entry = _Entry(data, prev, self._digest(prev, data))
        self._entries.append(entry)
        self._ids.add(event.event_id)
        if self.path:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(asdict(entry)) + "\n")
        return True

    def verify_chain(self) -> bool:
        prev = self.GENESIS
        for e in self._entries:
            if e.prev_hash != prev or e.hash != self._digest(prev, e.event):
                return False
            prev = e.hash
        return True

    def __iter__(self) -> Iterator[dict]:
        return (e.event for e in self._entries)

    def __len__(self) -> int:
        return len(self._entries)

    def totals(self, session_id: Optional[str] = None) -> dict:
        rows = [e for e in self if session_id is None or e["session_id"] == session_id]
        return {
            "events": len(rows),
            "active_human_min": sum(r["active_human_min"] for r in rows),
            "agent_runtime_min": sum(r["agent_runtime_min"] for r in rows),
            "overhead_min": sum(r["overhead_min"] for r in rows),
            "operating_cost": sum(r["operating_cost"] for r in rows),
            "completed": sum(r["status"] == Status.COMPLETED.value for r in rows),
            "failed": sum(r["status"] == Status.FAILED.value for r in rows),
            "pending_or_unknown": sum(
                r["status"] in (Status.PENDING.value, Status.UNKNOWN.value) for r in rows
            ),
        }

    def _load(self) -> None:
        with self.path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    raw = json.loads(line)
                    entry = _Entry(**raw)
                    self._entries.append(entry)
                    self._ids.add(entry.event["event_id"])
        if not self.verify_chain():
            raise ValueError(f"ledger at {self.path} failed hash-chain verification")
