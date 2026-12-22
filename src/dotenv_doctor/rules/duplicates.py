"""Duplicate key detection rule."""

from __future__ import annotations

from ..models import EnvFile, Finding, Severity
from .base import Rule


class DuplicateKeyRule(Rule):
    rule_id = "duplicate-key"
    default_severity = Severity.ERROR
    description = "Same key is defined more than once in the same file."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        seen: dict[str, int] = {}
        for entry in env_file.entry_items():
            assert entry.key is not None
            if entry.key in seen:
                first_line = seen[entry.key]
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=(
                            f"Duplicate key '{entry.key}' (first defined on line {first_line})."
                        ),
                        suggestion="Remove the duplicate entry or keep only the intended value.",
                    )
                )
            else:
                seen[entry.key] = entry.line_number
        return findings
