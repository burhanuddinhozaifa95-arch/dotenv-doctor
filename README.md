# dotenv-doctor

Zero-dependency Python CLI to **lint**, **diff**, **auto-fix**, and **safely redact** `.env` files.

Built with the Python 3.10+ standard library only—no runtime dependencies, works identically on Windows, macOS, and Linux, and drops straight into CI or `pre-commit`.

## Features

- **`lint`** — Catch invalid lines, unclosed quotes, invalid/duplicate keys, whitespace pitfalls, empty values, and likely real secrets accidentally committed in `.env.example` / `.env.sample` / `.env.template` files.
- **`diff`** — Compare a local `.env` file against `.env.example` to report missing, empty, and undocumented keys.
- **`redact`** — Generate a safe `.env.example` from a real `.env` file while preserving comments, blank lines, and ordering.
- **`fix`** — Preview or apply safe formatting fixes (spaces around `=`, trailing whitespace, CRLF → LF, optional `--sort` keeping comments attached).
- **CI-ready output** — `--format text`, `--format json`, and `--format github` (GitHub Actions annotations).
- **Flexible config** — Configure disabled rules, opt-in rules, ignored keys, and `--fail-on` severity in `.dotenv-doctor.json` or `[tool.dotenv-doctor]` inside `pyproject.toml`.

## Quick Start

Requires Python 3.10+.

```bash
git clone https://github.com/burhanuddinhozaifa95-arch/dotenv-doctor.git
cd dotenv-doctor
pip install -e .
```

Run without installing if you prefer:

```bash
# macOS / Linux
PYTHONPATH=src python3 -m dotenv_doctor --help

# Windows PowerShell
$env:PYTHONPATH = "src"
python -m dotenv_doctor --help
```

## Usage

### Lint `.env` files

```bash
# Auto-discover .env* files in the current directory
dotenv-doctor lint

# Lint specific files with JSON or GitHub Actions output
dotenv-doctor lint .env .env.example --format json
dotenv-doctor lint .env.example --format github --fail-on warning

# Enable an opt-in rule or disable one
dotenv-doctor lint --enable unsorted-keys --disable lowercase-key
```

### Diff `.env` against `.env.example`

```bash
dotenv-doctor diff .env .env.example
```

### Generate a safe `.env.example`

```bash
# Preview redacted output in stdout
dotenv-doctor redact .env

# Write to .env.example
dotenv-doctor redact .env -o .env.example

# Redact every non-empty value unconditionally
dotenv-doctor redact .env --redact-all -o .env.example
```

### Auto-fix formatting issues

```bash
# Dry-run preview (exits 1 if changes would be made)
dotenv-doctor fix .env .env.example

# Write fixes in place and sort keys alphabetically
dotenv-doctor fix --write --sort .env.example
```

### List built-in rules

```bash
dotenv-doctor rules
```

See [docs/RULES.md](docs/RULES.md) for the complete rule reference.

## Configuration

Create `.dotenv-doctor.json` in your repository root:

```json
{
  "disable": ["lowercase-key"],
  "enable": ["unsorted-keys"],
  "ignore-keys": ["LOCAL_DEBUG_FLAG"],
  "fail-on": "warning"
}
```

Or add a `[tool.dotenv-doctor]` section to `pyproject.toml`:

```toml
[tool.dotenv-doctor]
disable = ["lowercase-key"]
enable = ["unsorted-keys"]
ignore-keys = ["LOCAL_DEBUG_FLAG"]
fail-on = "error"
```

## Pre-commit Hook

Add to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/burhanuddinhozaifa95-arch/dotenv-doctor
    rev: v0.1.0
    hooks:
      - id: dotenv-doctor-lint
```

## Development & Contributing

Contributions are welcome! Check [CONTRIBUTING.md](CONTRIBUTING.md) for setup steps (under 2 minutes) and [docs/GOOD_FIRST_ISSUES.md](docs/GOOD_FIRST_ISSUES.md) for well-scoped ideas.

```bash
python -m unittest discover -s tests -v
```

## License

[MIT](LICENSE)
