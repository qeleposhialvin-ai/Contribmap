# Contributing to ContribMap

Thanks for considering a contribution.

## Before opening an issue

Please include the operating system, Python version, command used, expected result and actual result. Never include secrets or private repository contents.

## Development setup

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Pull requests

- Keep changes focused.
- Add or update tests for behavior changes.
- Explain why the change helps maintainers or contributors.
- Do not add network calls or telemetry without prior discussion and explicit documentation.
- Preserve read-only behavior.

## Reporting security issues

Do not publish sensitive vulnerability details in a public issue. Follow the private reporting instructions in `SECURITY.md`.
