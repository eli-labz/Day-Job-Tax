# Reference Architecture

The system extends an existing orchestrator through additive interfaces. When the feature is disabled, the orchestrator's current execution path is preserved.

## Layers → modules

| Layer | Responsibility | Module |
|---|---|---|
| Prompt and planning | Interpret objective and task dependencies | *(orchestrator)* |
| Allocation engine | Estimate and assign weighted workload | `src/allocation_engine` |
| Cognitive adapter | Expose task state and action-selection context | `src/brain_integration` |
| Computer-Use controller | Execute authorized GUI operations | `src/computer_use` |
| Desktop ownership | Coordinate input and handoffs | `src/computer_use` |
| Shared task memory | Track progress and dependencies | `src/brain_integration` (in-memory reference) |
| Verification and recovery | Check results and handle exceptions | `src/computer_use`, `src/allocation_engine` |
| Economic ledger | Attribute verified work, time and costs | `src/economic_ledger`, `src/day_job_tax` |
| Research and training | Evaluate isolated improvements | `src/autoresearch`, `src/model_learning` |

## Data flow

```
Prompt → task graph → human & agent queues → verified application state
       → labor ledger → research evaluation
                              ↓
        candidate improvements → validation → gated promotion (never direct mutation)
```

## Desktop state machine

```
          ┌──────────── human_interrupt (always) ───────────┐
          ▼                                                  │
IDLE ─► HUMAN_CONTROL ─► HANDOFF_PENDING ◄─► AGENT_CONTROL ─┘
  ▲                           │                    │
  │                           ▼                    ▼
  └──────────────────── VERIFICATION ◄─────────────┘
  ▲
  └── PAUSED_RECOVERY (any state; requires revalidation)
```

## Integration contract

- Versioned task and event schemas; explicit ownership; idempotent event handling (ledger deduplicates by `event_id`).
- Establish baseline regression tests before enabling new capabilities.
- A failed adapter disables the affected feature rather than destabilizing the orchestrator.

## BrainSimII status

**Blocked.** Local interfaces have not been inspected. `BrainSimIIAdapter` raises `UnsupportedInterface`. To unblock: inventory the local install, document supported state transitions, then implement `CognitiveAdapter` and add synchronization, restart-recovery and stale-event tests.
