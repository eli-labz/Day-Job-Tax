# Security Policy

## Reporting a vulnerability

Please **do not** open a public issue for security problems. Use GitHub's private vulnerability reporting ("Security" tab → "Report a vulnerability") on this repository. Include steps to reproduce, impact and affected versions. We aim to acknowledge reports within 5 business days.

## Supported versions

| Version | Supported |
|---|---|
| 0.1.x | ✅ |

## Security principles for this framework

Computer-Use agents act inside real applications, so the framework is designed around:

- **Least privilege** — agents act only within authorized scope and never expand their own authority to meet a numeric target.
- **Human priority** — humans can always interrupt, inspect and resume (`DesktopController.human_interrupt`).
- **No credentials in evidence** — ledger and action records hold redacted references only.
- **Tamper evidence** — the economic ledger is hash-chained and verified on load.
- **Pause on ambiguity** — unexpected state, failed postconditions or unclear authorization move the controller to *paused/recovery*.
- **Gated promotion** — research candidates and checkpoints cannot reach production when a mandatory permission or verification gate fails.

If you find a way to bypass any of these, please report it.
