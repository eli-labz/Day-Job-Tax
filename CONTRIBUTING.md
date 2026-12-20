# Contributing to Day-Job-Tax

Thanks for your interest. This is a research framework, so contributions are held to measurement-integrity standards as well as code quality.

## Getting started

```bash
pip install -e ".[dev]"
pytest
```

## Workflow

1. Open an issue describing the change and which white-paper section it relates to.
2. Branch from `main` (`feature/...`, `fix/...`, `research/...`).
3. Add or update tests. Metric changes must keep the white-paper reproduction tests passing or explain why the paper is being revised.
4. Open a pull request with a summary, test results and any changed assumptions.

## Measurement-integrity rules

- Never clamp DJT above 100% or negative recovery.
- Missing data is `None` / *unavailable*, never zero.
- Label every value as measured, estimated or unavailable.
- Do not award credit for unverified or duplicate work.
- Do not present modeled economic figures as observed results.
- Simulated participants may test software, not human productivity.

## Human-subjects research

Contributions involving real participants require documented consent, consent-based task records (no keystroke surveillance) and redacted evidence. Do not commit raw participant data.

## Code style

Python ≥ 3.10, type hints, standard library where possible, small focused modules.
