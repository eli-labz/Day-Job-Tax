# Benchmarks

`acceptance_gates.py` evaluates a results file against the white paper's proposed performance targets (p.18).

```bash
python benchmarks/acceptance_gates.py results.json
```

A missing measurement is reported as *unavailable*, never as a pass. See [example_results.json](example_results.json) for the expected keys.
