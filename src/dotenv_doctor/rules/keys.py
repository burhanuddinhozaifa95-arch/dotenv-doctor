"""Key naming and ordering rules for .env files."""

from __future__ import annotations

import re

from ..models import EnvFile, Finding, Severity
from .base import Rule

_VALID_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_UPPER_SNAKE_RE = re.compile(r"^[A-Z_][A-Z0-9_]*$")


class InvalidKeyRule(Rule):
    rule_id = "invalid-key"
    default_severity = Severity.ERROR
    description = "Key name does not follow valid POSIX environment variable syntax."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            assert entry.key is not None
            if not _VALID_KEY_RE.match(entry.key):
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Invalid key name '{entry.key}'.",
                        suggestion="Use only letters, digits, and underscores, starting with a letter or '_'.",
                    )
                )
        return findings


class LowercaseKeyRule(Rule):
    rule_id = "lowercase-key"
    default_severity = Severity.INFO
    description = "Key contains lowercase characters instead of UPPER_SNAKE_CASE."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            assert entry.key is not None
            if _VALID_KEY_RE.match(entry.key) and not _UPPER_SNAKE_RE.match(entry.key):
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Key '{entry.key}' is not UPPER_SNAKE_CASE.",
                        suggestion=f"Consider renaming to '{entry.key.upper()}'.",
                    )
                )
        return findings


class UnsortedKeysRule(Rule):
    rule_id = "unsorted-keys"
    default_severity = Severity.INFO
    default_enabled = False
    description = "Keys are not sorted alphabetically (opt-in rule)."

    def check(self, env_file: EnvFile) -> list[Finding]:
        findings: list[Finding] = []
        prev_key: str | None = None
        for entry in env_file.entry_items():
            assert entry.key is not None
            if prev_key is not None and entry.key < prev_key:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=f"Key '{entry.key}' should come before '{prev_key}'.",
                        suggestion="Run `dotenv-doctor fix --sort --write` to sort entries.",
                    )
                )
            prev_key = entry.key
        return findings
