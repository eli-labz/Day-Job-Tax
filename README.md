<p align="center">
<img width="1344" height="756" alt="djt" src="https://github.com/user-attachments/assets/c92fb18a-b205-4d97-b906-8e70aeb8c51c" />

</p>

# Day-Job-Tax

An open-source research framework for measuring, optimizing, and validating human-AI digital economic labor through 50/50 Computer-Use collaboration, economic accounting, and cognitive debt measurement.

> A reliable digital coworker should share the human's day job rather than become another day job to manage.

📄 **White paper:** [`whitepaper/ELI_Labz_Day_Job_Tax_White_Paper.pdf`](whitepaper/ELI_Labz_Day_Job_Tax_White_Paper.pdf)

## Core metrics

| Metric | Definition |
|---|---|
| **Day Job Tax (DJT)** | `DJT = 100 × (Tₕ + T꜀ + Tᵥ + Tᵣ) / T₀` — human labor during collaboration as a share of the human-only baseline |
| **Verified agent labor (AL)** | `AL = 100 × Σ(wᵢ × aᵢ × qᵢ) / Σwᵢ` — frozen weights × agent ownership × verified quality |
| **Net modeled value** | recovered hours × hourly labor cost − agent operating cost |
| **Cognitive Debt Index (CDI)** | weighted 0–100 score across five dimensions (experimental, not clinically validated) |

## Repository layout

```
Day-Job-Tax/
├── whitepaper/            White paper (PDF)
├── research/              Hypotheses and research notes
├── src/
│   ├── allocation_engine/ Frozen task weights, 50/50 allocation, verified attribution
│   ├── computer_use/      Desktop lease + handoff state machine, verified GUI actions
│   ├── economic_ledger/   Hash-chained, deduplicated ledger + economic value model
│   ├── day_job_tax/       DJT metric (no clamping, undefined-baseline handling)
│   ├── cognitive_debt/    Experimental Cognitive Debt Index
│   ├── brain_integration/ Cognitive-state adapter contract (BrainSimII: BLOCKED)
│   ├── autoresearch/      Bounded, reproducible experiment records
│   └── model_learning/    Checkpoint manifests and promotion gates
├── benchmarks/            Performance acceptance gates
├── datasets/              Task sets and baselines (IT PM case)
├── experiments/           Experiment protocol templates and records
├── examples/              Runnable walkthroughs
├── dashboard/             Static metrics dashboard
├── tests/                 Unit tests reproducing the white paper's tables
├── docs/                  Architecture and metric specifications
└── assets/                Logo and images
```

## Quick start

```bash
git clone https://github.com/eli-labz/Day-Job-Tax.git
cd Day-Job-Tax
pip install -e ".[dev]"
pytest                                    # 44 tests, reproduce paper tables
python examples/whitepaper_walkthrough.py # print every worked example
```

```python
from day_job_tax import SessionTimes, day_job_tax

r = day_job_tax(SessionTimes(baseline=480, human_execution=240, coordination=24))
print(r.djt_percent, r.labor_recovered_percent)   # 55.0 45.0
```

## Implementation status

| Module | Status |
|---|---|
| `day_job_tax`, `allocation_engine`, `economic_ledger`, `cognitive_debt` | ✅ Implemented and tested |
| `computer_use` | 🟡 State machine + verification loop; real GUI driver not included |
| `autoresearch`, `model_learning` | 🟡 Records and gates; no training pipeline |
| `brain_integration` | 🔴 Interface only; BrainSimII not yet inspected |
| Human pilot | 🔴 Not conducted — no empirical productivity result is claimed |

See [ROADMAP.md](ROADMAP.md) for the phased plan.

## Research limitations

The 50/50 allocation, Day Job Tax and Cognitive Debt Index are proposed constructs. Economic figures are modeled scenarios, not observed savings. Acceptance thresholds are proposed engineering targets, not industry standards.

## Citation

See [CITATION.cff](CITATION.cff).

## License

Apache 2.0 — see [LICENSE](LICENSE).
