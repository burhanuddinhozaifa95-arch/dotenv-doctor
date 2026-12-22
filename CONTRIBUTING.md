# Contributing to dotenv-doctor

Thanks for your interest in contributing! `dotenv-doctor` is intentionally small, dependency-free, and easy to work on.

## 2-Minute Local Setup

Requirements: Python 3.10+ (no external packages needed).

```bash
git clone https://github.com/burhanuddinhozaifa95-arch/dotenv-doctor.git
cd dotenv-doctor
pip install --no-build-isolation --no-deps -e .
python -m unittest discover -s tests -v
```

If you prefer not to install editable, run tests directly:

```bash
# macOS / Linux
PYTHONPATH=src python3 -m unittest discover -s tests -v

# Windows PowerShell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

## Project Layout

```text
src/dotenv_doctor/
  models.py      # Shared dataclasses (EnvEntry, EnvFile, Finding, Severity)
  parser.py      # Line-based .env parser
  config.py      # .dotenv-doctor.json & pyproject.toml loader
  diff.py        # .env vs .env.example comparison
  redactor.py    # Safe template generator
  fixer.py       # Formatting auto-fixer
  formatters.py  # text, json, and github output formatters
  cli.py         # argparse CLI subcommands
  rules/         # One focused module per rule group
tests/           # stdlib unittest suite
docs/            # Rule reference and starter issue ideas
```

## Adding a New Lint Rule

1. Create a subclass of `Rule` in `src/dotenv_doctor/rules/` (reuse an existing module or add a new one).
2. Give it a unique kebab-case `rule_id`, a `default_severity`, a clear `description`, and decide whether `default_enabled` should be `True` or `False` (opt-in).
3. Register an instance in `ALL_RULES` inside `src/dotenv_doctor/rules/__init__.py`.
4. Add unit tests in `tests/test_rules.py` covering both passing and failing lines (never put real or scanner-triggering tokens in test code—build synthetic test strings dynamically).
5. Document the rule in `docs/RULES.md`.

## Design Guidelines

- **Zero runtime dependencies:** stick to the Python standard library so `dotenv-doctor` stays lightweight and portable.
- **Cross-platform:** handle Windows CRLF (`\r\n`), POSIX LF (`\n`), and `pathlib.Path` properly.
- **Never leak secrets in PRs, issues, or tests:** always use synthetic or redacted values.
- **Keep PRs focused:** one logical change per pull request, with tests and clear description of what changed and why.

## Reporting Bugs or Proposing Rules

Use the GitHub issue templates under `.github/ISSUE_TEMPLATE/`. Please include a minimal **redacted** `.env` snippet and your Python version/OS.
