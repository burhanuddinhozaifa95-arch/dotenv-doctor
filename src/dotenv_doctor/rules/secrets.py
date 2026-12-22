"""Secret detection rule for committed template/example .env files."""

from __future__ import annotations

import re

from ..models import EnvFile, Finding, Severity
from .base import Rule

# Each tuple is (label, compiled pattern).
SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("AWS Access Key ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub Personal Access Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("GitHub Fine-Grained Token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("Anthropic API Key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("OpenAI-style API Key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{16,}\b")),
    ("Stripe Live Secret Key", re.compile(r"\bsk_live_[A-Za-z0-9]{16,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    (
        "Private Key Header",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ),
)

_PLACEHOLDER_MARKERS = (
    "your_",
    "your-",
    "changeme",
    "change-me",
    "change_me",
    "replace_me",
    "replace-me",
    "placeholder",
    "example",
    "dummy",
    "sample",
    "<",
    "todo",
    "xxxx",
)


def is_placeholder_value(value: str) -> bool:
    """Return True if a value clearly looks like a safe placeholder."""
    lowered = value.strip().lower()
    if lowered == "":
        return True
    if lowered.startswith("<") and lowered.endswith(">"):
        return True
    return any(marker in lowered for marker in _PLACEHOLDER_MARKERS)


def detect_secret(value: str) -> str | None:
    """Return the matched secret label if value resembles a real credential."""
    if not value or is_placeholder_value(value):
        return None
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(value):
            return label
    return None


class SecretInExampleRule(Rule):
    rule_id = "secret-in-example"
    default_severity = Severity.ERROR
    description = "Detects likely real credentials committed in .env.example / template files."

    def check(self, env_file: EnvFile) -> list[Finding]:
        if not env_file.is_example:
            return []
        findings: list[Finding] = []
        for entry in env_file.entry_items():
            label = detect_secret(entry.value or "")
            if label is not None:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        severity=self.default_severity,
                        path=env_file.path,
                        line=entry.line_number,
                        key=entry.key,
                        message=(
                            f"Possible {label} found in example file for key '{entry.key}'."
                        ),
                        suggestion="Replace with a placeholder (e.g., <CHANGE_ME>) and rotate the key.",
                    )
                )
        return findings
