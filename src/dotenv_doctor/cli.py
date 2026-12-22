"""Command-line interface for dotenv-doctor."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from . import __version__
from .config import load_config
from .diff import diff_env_files
from .fixer import fix_env_file
from .formatters import format_findings
from .models import Finding
from .parser import parse_file
from .redactor import DEFAULT_PLACEHOLDER, redact_env_file
from .rules import ALL_RULES, run_rules

_SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".tox", "dist", "build"}


def discover_env_files(root: Path | None = None) -> list[Path]:
    """Find .env* files in the given directory without descending into noise folders."""
    base = root or Path.cwd()
    found: list[Path] = []
    for child in sorted(base.iterdir()):
        if child.name in _SKIP_DIRS:
            continue
        if child.is_file() and (child.name == ".env" or child.name.startswith(".env.")):
            found.append(child)
    return found


def _add_common_flags(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--format",
        choices=("text", "json", "github"),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--config",
        help="Path to a .dotenv-doctor.json or pyproject.toml configuration file.",
    )
    parser.add_argument(
        "--disable",
        action="append",
        default=[],
        metavar="RULE_ID",
        help="Disable a rule by ID (repeatable).",
    )
    parser.add_argument(
        "--enable",
        action="append",
        default=[],
        metavar="RULE_ID",
        help="Enable an opt-in rule by ID (repeatable).",
    )
    parser.add_argument(
        "--ignore-key",
        action="append",
        default=[],
        metavar="KEY",
        help="Ignore findings for a specific key name (repeatable).",
    )
    parser.add_argument(
        "--fail-on",
        choices=("error", "warning", "info"),
        default=None,
        help="Minimum severity that causes a non-zero exit code (default: error).",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dotenv-doctor",
        description="Zero-dependency CLI to lint, diff, fix, and safely redact .env files.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"dotenv-doctor {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    lint_parser = subparsers.add_parser("lint", help="Lint one or more .env files.")
    lint_parser.add_argument(
        "files",
        nargs="*",
        help="Files to lint. Defaults to .env* files in the current directory.",
    )
    _add_common_flags(lint_parser)

    diff_parser = subparsers.add_parser(
        "diff", help="Compare a .env file against a .env.example template."
    )
    diff_parser.add_argument("target", help="Path to your local .env file.")
    diff_parser.add_argument("example", help="Path to the reference .env.example file.")
    _add_common_flags(diff_parser)

    redact_parser = subparsers.add_parser(
        "redact", help="Generate a safe .env.example from a real .env file."
    )
    redact_parser.add_argument("input", help="Source .env file.")
    redact_parser.add_argument(
        "-o",
        "--output",
        help="Output file path. Prints to stdout if omitted.",
    )
    redact_parser.add_argument(
        "--placeholder",
        default=DEFAULT_PLACEHOLDER,
        help=f"Replacement placeholder for redacted values (default: {DEFAULT_PLACEHOLDER}).",
    )
    redact_parser.add_argument(
        "--redact-all",
        action="store_true",
        help="Redact every non-empty value regardless of key name.",
    )

    fix_parser = subparsers.add_parser(
        "fix", help="Safely auto-fix spacing and line endings in .env files."
    )
    fix_parser.add_argument("files", nargs="+", help="Files to inspect or fix.")
    fix_parser.add_argument(
        "--write",
        action="store_true",
        help="Write fixes back to disk instead of dry-run preview.",
    )
    fix_parser.add_argument(
        "--sort",
        action="store_true",
        help="Sort entries alphabetically while keeping preceding comments attached.",
    )

    subparsers.add_parser("rules", help="List all built-in lint rules.")
    return parser


def _exit_code_for_findings(findings: list[Finding], fail_on) -> int:
    if any(item.severity.meets(fail_on) for item in findings):
        return 1
    return 0


def _cmd_lint(args: argparse.Namespace) -> int:
    config = load_config(args.config).merge_overrides(
        disable=args.disable,
        enable=args.enable,
        ignore_keys=args.ignore_key,
        fail_on=args.fail_on,
    )
    targets = [Path(p) for p in args.files] if args.files else discover_env_files()
    if not targets:
        print("No .env files found.", file=sys.stderr)
        return 0

    all_findings: list[Finding] = []
    for path in targets:
        if not path.is_file():
            print(f"Error: file not found: {path}", file=sys.stderr)
            return 2
        env_file = parse_file(path)
        all_findings.extend(run_rules(env_file, config))

    rendered = format_findings(all_findings, args.format)
    if rendered:
        print(rendered)
    return _exit_code_for_findings(all_findings, config.fail_on)


def _cmd_diff(args: argparse.Namespace) -> int:
    config = load_config(args.config).merge_overrides(
        disable=args.disable,
        enable=args.enable,
        ignore_keys=args.ignore_key,
        fail_on=args.fail_on,
    )
    target_path = Path(args.target)
    example_path = Path(args.example)
    if not target_path.is_file():
        print(f"Error: target file not found: {target_path}", file=sys.stderr)
        return 2
    if not example_path.is_file():
        print(f"Error: example file not found: {example_path}", file=sys.stderr)
        return 2

    findings = diff_env_files(
        parse_file(target_path),
        parse_file(example_path),
        ignored_keys=config.ignored_keys,
    )
    rendered = format_findings(findings, args.format)
    if rendered:
        print(rendered)
    return _exit_code_for_findings(findings, config.fail_on)


def _cmd_redact(args: argparse.Namespace) -> int:
    input_path = Path(args.input)
    if not input_path.is_file():
        print(f"Error: input file not found: {input_path}", file=sys.stderr)
        return 2

    rendered = redact_env_file(
        parse_file(input_path),
        placeholder=args.placeholder,
        redact_all=args.redact_all,
    )
    if args.output:
        out_path = Path(args.output)
        out_path.write_text(rendered, encoding="utf-8", newline="\n")
        print(f"Wrote redacted template to {out_path}")
    else:
        sys.stdout.write(rendered)
    return 0


def _cmd_fix(args: argparse.Namespace) -> int:
    needs_changes = False
    for raw_path in args.files:
        path = Path(raw_path)
        if not path.is_file():
            print(f"Error: file not found: {path}", file=sys.stderr)
            return 2
        result = fix_env_file(parse_file(path), sort_keys=args.sort)
        if not result.modified:
            print(f"{path}: already clean")
            continue

        needs_changes = True
        if args.write:
            path.write_text(result.content, encoding="utf-8", newline="\n")
            print(f"{path}: fixed ({len(result.changes)} change(s))")
        else:
            print(f"{path}: would make {len(result.changes)} change(s):")
            for change in result.changes:
                print(f"  - {change}")

    if needs_changes and not args.write:
        return 1
    return 0


def _cmd_rules() -> int:
    for rule in ALL_RULES:
        state = "default" if rule.default_enabled else "opt-in"
        print(
            f"{rule.rule_id:<28} {rule.default_severity.value:<8} "
            f"[{state:<7}] {rule.description}"
        )
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "lint":
            return _cmd_lint(args)
        if args.command == "diff":
            return _cmd_diff(args)
        if args.command == "redact":
            return _cmd_redact(args)
        if args.command == "fix":
            return _cmd_fix(args)
        if args.command == "rules":
            return _cmd_rules()
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    parser.error(f"Unknown command: {args.command}")
    return 2
