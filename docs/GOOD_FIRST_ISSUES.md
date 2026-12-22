# Good First Issue Ideas

Ready-to-open GitHub issue drafts tied to real files in this repository. Copy any of these into GitHub Issues and apply the `good first issue` / `help wanted` labels.

## 1. Strip UTF-8 BOM on Windows-saved `.env` files
- **Where:** `src/dotenv_doctor/parser.py` (`parse_file` and `parse_text`)
- **Problem:** Files saved with UTF-8 BOM in some Windows editors start line 1 with `\ufeff`, turning `FOO=bar` into an `invalid-key` error.
- **Suggested approach:** Open files with `encoding="utf-8-sig"` in `parse_file`, and optionally strip a leading `\ufeff` in `parse_text`. Add a unit test in `tests/test_parser.py`.
- **Done when:** A BOM-prefixed `.env` parses `FOO=bar` cleanly with zero findings.

## 2. Add `port-out-of-range` opt-in rule for `*_PORT` keys
- **Where:** New rule class in `src/dotenv_doctor/rules/` + register in `ALL_RULES` in `src/dotenv_doctor/rules/__init__.py`
- **Problem:** Typos like `PORT=80800` or `DB_PORT=abc` silently pass linting.
- **Suggested approach:** For keys ending in `_PORT` or equal to `PORT`, validate that non-empty, non-placeholder values are integers in `1..65535`. Add `default_enabled = False` (or `WARNING`), unit tests in `tests/test_rules.py`, and document it in `docs/RULES.md`.
- **Done when:** `PORT=0`, `PORT=99999`, and `PORT=abc` produce findings while `PORT=5432` and `PORT=<CHANGE_ME>` pass.

## 3. Add `--color=auto|always|never` support respecting `NO_COLOR`
- **Where:** `src/dotenv_doctor/formatters.py` (`format_text`) and `src/dotenv_doctor/cli.py`
- **Problem:** Plain-text output currently has no severity color highlighting in interactive terminals.
- **Suggested approach:** Add optional `use_color: bool = False` to `format_text`, auto-enable only when stdout is a TTY and `NO_COLOR` is unset, and expose `--color` on `lint` and `diff`.
- **Done when:** Colors render only when enabled, JSON/GitHub formats stay untouched, and unit tests verify both plain and colored modes.

## 4. Add `sarif` output formatter for GitHub Code Scanning
- **Where:** `src/dotenv_doctor/formatters.py` and `--format` choices in `src/dotenv_doctor/cli.py`
- **Problem:** Teams using GitHub Security Code Scanning want SARIF 2.1.0 output rather than workflow annotations.
- **Suggested approach:** Add `format_sarif(findings)` emitting valid SARIF JSON with `ruleId`, `level`, `message.text`, and `physicalLocation`. Add tests in `tests/test_config_and_formatters.py`.
- **Done when:** `--format sarif` produces valid SARIF 2.1.0 JSON for both empty and non-empty finding lists.

## 5. Support `--recursive` directory discovery in `lint`
- **Where:** `src/dotenv_doctor/cli.py` (`discover_env_files`)
- **Problem:** Monorepos keep `.env.example` files inside subdirectories (`apps/api/`, `services/worker/`), while `discover_env_files` currently only inspects the top-level directory.
- **Suggested approach:** Add `--recursive` flag using `os.walk` while pruning `_SKIP_DIRS` so `node_modules` and `.venv` are never traversed. Add a CLI test with nested temp folders in `tests/test_cli.py`.
- **Done when:** `dotenv-doctor lint --recursive` discovers nested `.env*` files while skipping ignored directories.
