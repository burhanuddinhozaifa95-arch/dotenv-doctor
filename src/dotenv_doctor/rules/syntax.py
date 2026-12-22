"""Syntax validation rules for .env files."""

from __future__ import annotations

from ..models import EnvFile, Finding, Severity
from .base import Rule


class InvalidLineRule(Rule):
    rule_id = "invalid-line"
    default_severity = Severity.ERROR
    description = "Line is not blank, a comment, or a valid KEY=VALUE assignment."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entries:
            if entry.kind == "invalid":
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        message="Malformed line: expected KEY=VALUE format or a '#' comment.",
                        suggestion="Add a valid key before '=' or comment out the line with '#'.",
                    )
                )
        return findings


class UnclosedQuoteRule(Rule):
    rule_id = "unclosed-quote"
    default_severity = Severity.ERROR
    description = "Quoted value is missing its matching closing quote."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            if entry.has_unclosed_quote:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Value for '{entry.key}' has an unclosed {entry.quote} quote.",
                        suggestion=f"Add a matching closing {entry.quote} quote.",
                    )
                )
        return findings


class TrailingJunkAfterQuoteRule(Rule):
    rule_id = "trailing-junk-after-quote"
    default_severity = Severity.ERROR
    description = "Unexpected characters appear after a quoted value's closing quote."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            if entry.trailing_after_quote:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=(
                            f"Unexpected characters after closing {entry.quote} quote "
                            f"for '{entry.key}'."
                        ),
                        suggestion="Remove trailing text or prefix an inline comment with '#'.",
                    )
                )
        return findings
