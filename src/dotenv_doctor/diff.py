"""Compare a target .env file against a reference .env.example template."""

from __future__ import annotations

from .models import EnvFile, Finding, Severity


def diff_env_files(
    target: EnvFile,
    example: EnvFile,
    *,
    ignored_keys: set[str] | None = None,
) -> list[Finding]:
    """Compare target against example and report missing, empty, and extra keys."""
    ignored = ignored_keys or set()
    findings: list[Finding] = []

    target_map = target.as_dict()
    example_map = example.as_dict()
    target_lines: dict[str, int] = {}
    for entry in target.entry_items():
        assert entry.key is not None
        target_lines[entry.key] = entry.line_number

    example_lines: dict[str, int] = {}
    for entry in example.entry_items():
        assert entry.key is not None
        if entry.key not in example_lines:
            example_lines[entry.key] = entry.line_number

    for key in example.ordered_keys():
        if key in ignored:
            continue
        if key not in target_map:
            findings.append(
                Finding(
                    rule_id="missing-key",
                    severity=Severity.ERROR,
                    path=target.path,
                    line=example_lines[key],
                    key=key,
                    message=(
                        f"Key '{key}' is defined in '{example.path}' "
                        f"but missing from '{target.path}'."
                    ),
                    suggestion=f"Add '{key}' to '{target.path}'.",
                )
            )
        elif target_map[key] == "":
            findings.append(
                Finding(
                    rule_id="empty-required-key",
                    severity=Severity.WARNING,
                    path=target.path,
                    line=target_lines[key],
                    key=key,
                    message=f"Key '{key}' is present in '{target.path}' but empty.",
                    suggestion=f"Set a value for '{key}' or add it to ignored keys.",
                )
            )

    for key in target.ordered_keys():
        if key in ignored:
            continue
        if key not in example_map:
            findings.append(
                Finding(
                    rule_id="extra-key",
                    severity=Severity.INFO,
                    path=target.path,
                    line=target_lines[key],
                    key=key,
                    message=(
                        f"Key '{key}' is present in '{target.path}' "
                        f"but not documented in '{example.path}'."
                    ),
                    suggestion=f"Add '{key}' (with a placeholder value) to '{example.path}'.",
                )
            )

    findings.sort(key=lambda item: (item.line, item.rule_id))
    return findings
