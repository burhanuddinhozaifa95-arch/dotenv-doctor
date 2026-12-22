"""Safely generate a .env.example template from a real .env file."""

from __future__ import annotations

import re

from .models import EnvFile
from .rules.secrets import detect_secret

_SENSITIVE_KEY_RE = re.compile(
    r"(?:SECRET|TOKEN|PASSWORD|PASSWD|PASS|PWD|API_?KEY|PRIVATE_?KEY|"
    r"ACCESS_?KEY|AUTH|CREDENTIAL|WEBHOOK|DSN|DATABASE_URL|"
    r"CONNECTION_STRING|SIGNING_?KEY|ENCRYPTION_?KEY|CLIENT_SECRET|"
    r"SESSION_KEY|BEARER)",
    re.IGNORECASE,
)

DEFAULT_PLACEHOLDER = "<CHANGE_ME>"


def is_sensitive_entry(key: str, value: str) -> bool:
    """Return True if the key name or value suggests a secret or credential."""
    if _SENSITIVE_KEY_RE.search(key):
        return True
    return detect_secret(value) is not None


def redact_env_file(
    env_file: EnvFile,
    *,
    placeholder: str = DEFAULT_PLACEHOLDER,
    redact_all: bool = False,
) -> str:
    """Render a redacted .env.example preserving comments, blank lines, and order."""
    output_lines: list[str] = []

    for entry in env_file.entries:
        if entry.kind != "entry" or entry.key is None:
            output_lines.append(entry.raw_line)
            continue

        value = entry.value or ""
        if value == "":
            output_lines.append(entry.raw_line)
            continue

        should_redact = redact_all or is_sensitive_entry(entry.key, value)
        if not should_redact:
            output_lines.append(entry.raw_line)
            continue

        prefix = "export " if entry.has_export_prefix else ""
        comment_suffix = f" {entry.inline_comment}" if entry.inline_comment else ""
        output_lines.append(f"{prefix}{entry.key}={placeholder}{comment_suffix}")

    if not output_lines:
        return ""
    return "\n".join(output_lines) + "\n"
