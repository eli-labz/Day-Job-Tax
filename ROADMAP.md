# Roadmap

Each phase is gated by evidence and reversible integration (white paper p.19).

| # | Phase | Exit evidence | Status |
|---|---|---|---|
| 1 | Discovery | Repository inventory, interfaces, baseline tests | 🟡 In progress |
| 2 | Instrumentation | Task schemas, ledger and metric unit tests | ✅ Initial implementation (`src/`, `tests/`) |
| 3 | Controlled execution | GUI evidence, handoff and recovery tests | 🟡 State machine done; real GUI driver needed |
| 4 | Cognitive integration | State synchronization and restart tests | 🔴 Blocked: BrainSimII interfaces not inspected |
| 5 | Research enablement | Agent-owned bounded experiment record | 🟡 Records + budgets done |
| 6 | Model evaluation | Compatible candidate or documented blocker | 🟡 Promotion gate done; no training pathway |
| 7 | Human pilot | Matched baseline and collaboration results | 🔴 Not started |
| 8 | Deployment | Authorized promotion and rollback plan | 🔴 Not started |

## Near-term

- [ ] `GuiDriver` reference implementation for a test application
- [ ] Persisted session runner tying allocation → controller → ledger → DJT
- [ ] Dashboard reading live ledger exports
- [ ] Pilot protocol pre-registration (`experiments/protocol_template.yaml`)
- [ ] CDI scoring anchors and inter-rater reliability study

## Investment decision

Advance beyond pilot only when verified quality, residual human labor and attributable costs support the business case. If evidence is inconclusive, continue controlled research rather than presenting modeled returns as realized benefits.
