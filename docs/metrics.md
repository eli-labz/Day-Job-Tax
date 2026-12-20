# Metric Specifications

All times are in minutes. Human time categories are mutually exclusive.

## Day Job Tax

```
DJT = 100 × (Tₕ + T꜀ + Tᵥ + Tᵣ) / T₀
Human labor recovered (%) = 100 − DJT
Recovered hours = [T₀ − (Tₕ + T꜀ + Tᵥ + Tᵣ)] / 60
```

| Symbol | Meaning |
|---|---|
| T₀ | Human-only baseline |
| Tₕ | Human execution |
| T꜀ | Coordination (includes prompting and context switching) |
| Tᵥ | Verification |
| Tᵣ | Correction |
| Tₐ | Agent execution (recorded separately, not in DJT) |

Rules: zero or missing baseline → undefined. Incomplete deliverables → flagged. No clamping.

## Weighted attribution

```
AL = 100 × Σ(wᵢ × aᵢ × qᵢ) / Σwᵢ
```

Weights are frozen before execution. Unverified tasks get q = 0. Incomplete work remains a separate *uncredited* category. Partial credit only under a predefined rubric.

## Economics

```
Net modeled value = recovered hours × hourly labor cost − agent operating cost
```

Default assumptions: 8 h baseline, 4 h human execution, $60/h, $10/day agent cost, 250 days. Financial break-even = 230 min overhead; labor break-even = 240 min.

## Cognitive Debt Index (experimental)

| Dimension | Weight |
|---|---|
| Situational awareness loss | 25% |
| Independent execution loss | 25% |
| Unnecessary dependency | 20% |
| Unverified assumptions | 15% |
| Knowledge retention deficit | 15% |

Missing any dimension → score unavailable. Not a clinical or validated instrument.

## Acceptance gates

See `benchmarks/acceptance_gates.py`. A missing measurement is *unavailable*, never a pass.
