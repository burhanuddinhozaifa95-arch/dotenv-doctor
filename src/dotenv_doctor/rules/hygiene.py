"""Formatting and whitespace hygiene rules for .env files."""

from __future__ import annotations

from ..models import EnvFile, Finding, Severity
from .base import Rule


class WhitespaceAroundEqualsRule(Rule):
    rule_id = "whitespace-around-equals"
    default_severity = Severity.WARNING
    description = "Whitespace immediately before or after '=' can break strict dotenv loaders."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            if entry.space_around_equals:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Extra whitespace around '=' for key '{entry.key}'.",
                        suggestion="Use KEY=VALUE with no spaces around '='.",
                    )
                )
        return findings


class TrailingWhitespaceRule(Rule):
    rule_id = "trailing-whitespace"
    default_severity = Severity.WARNING
    description = "Unquoted value ends with trailing whitespace."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            if entry.trailing_whitespace:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Trailing whitespace on line for key '{entry.key}'.",
                        suggestion="Trim trailing spaces or quote the value if whitespace is intentional.",
                    )
                )
        return findings


class UnquotedSpaceRule(Rule):
    rule_id = "unquoted-space"
    default_severity = Severity.WARNING
    description = "Unquoted value contains spaces, which breaks shell `source` loading."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            if (
                entry.quote is None
                and not entry.has_unclosed_quote
                and entry.value is not None
                and any(ch.isspace() for ch in entry.value)
            ):
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Unquoted value for '{entry.key}' contains spaces.",
                        suggestion="Wrap the value in double or single quotes.",
                    )
                )
        return findings


class EmptyValueRule(Rule):
    rule_id = "empty-value"
    default_severity = Severity.WARNING
    description = "Key is assigned an empty value (ignored for .env.example template files)."

    def check(self, env_file: EnvFile) -> list[Finding]:
        if env_file.is_example:
            return []
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            if not entry.has_unclosed_quote and (entry.value is None or entry.value == ""):
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Key '{entry.key}' has an empty value.",
                        suggestion="Set a value or remove the key if it is unused.",
                    )
                )
        return findings
