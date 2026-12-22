"""Opt-in validation for port settings."""

from __future__ import annotations

from ..models import EnvFile, Finding, Severity
from .base import Rule
from .secrets import is_placeholder_value


class PortOutOfRangeRule(Rule):
    rule_id = "port-out-of-range"
    default_severity = Severity.WARNING
    default_enabled = False
    description = "Check PORT and *_PORT values are integers from 1 to 65535."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            key = entry.key
            if not key or not (key == "PORT" or key.endswith("_PORT")):
                continue
            value = entry.value or ""
            if is_placeholder_value(value):
                continue
            # Bound the conversion even for arbitrarily long numeric input.
            digits = value.lstrip("0")
            if digits and len(digits) <= 5 and digits.isascii() and digits.isdecimal():
                if int(digits) <= 65535:
                    continue
            findings.append(
                Finding(
                    rule_id=self.rule_id,
                    severity=self.default_severity,
                    path=env_file.path,
                    line=entry.line_number,
                    key=key,
                    message=f"Expected an integer from 1 to 65535 for {key}.",
                    suggestion="Set a valid port number.",
                )
            )
        return findings
