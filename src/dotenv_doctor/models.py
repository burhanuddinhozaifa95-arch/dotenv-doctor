"""Data models shared across parser, rules, formatters, and commands."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Literal


class Severity(str, Enum):
    """Finding severity ordered from lowest to highest."""

    INFO = "info"
    WARNING = "warning"
    ERROR = "error"

    @property
    def rank(self) -> int:
        return {
            Severity.INFO: 1,
            Severity.WARNING: 2,
            Severity.ERROR: 3,
        }[self]

    def meets(self, threshold: Severity) -> bool:
        return self.rank >= threshold.rank


EntryKind = Literal["entry", "comment", "blank", "invalid"]


@dataclass(frozen=True)
class EnvEntry:
    """Single line parsed from a .env file."""

    line_number: int
    raw_line: str
    kind: EntryKind
    key: str | None = None
    raw_key: str | None = None
    raw_value: str | None = None
    value: str | None = None
    quote: str | None = None
    has_unclosed_quote: bool = False
    trailing_after_quote: bool = False
    has_export_prefix: bool = False
    space_around_equals: bool = False
    trailing_whitespace: bool = False
    inline_comment: str | None = None
    has_crlf: bool = False


@dataclass(frozen=True)
class EnvFile:
    """Parsed representation of a .env file."""

    path: str
    entries: list[EnvEntry] = field(default_factory=list)
    is_example: bool = False

    def entry_items(self) -> list[EnvEntry]:
        """Return only key-value entry lines."""
        return [e for e in self.entries if e.kind == "entry" and e.key is not None]

    def as_dict(self) -> dict[str, str]:
        """Return key-to-value mapping using last-write-wins semantics."""
        result: dict[str, str] = {}
        for entry in self.entry_items():
            assert entry.key is not None
            result[entry.key] = entry.value or ""
        return result

    def ordered_keys(self) -> list[str]:
        """Return unique keys in order of first appearance."""
        seen: set[str] = set()
        keys: list[str] = []
        for entry in self.entry_items():
            assert entry.key is not None
            if entry.key not in seen:
                seen.add(entry.key)
                keys.append(entry.key)
        return keys


@dataclass(frozen=True)
class Finding:
    """Single diagnostic finding emitted by a rule or diff check."""

    rule_id: str
    severity: Severity
    path: str
    line: int
    message: str
    key: str | None = None
    suggestion: str | None = None

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "path": self.path,
            "line": self.line,
            "message": self.message,
        }
        if self.key is not None:
            data["key"] = self.key
        if self.suggestion is not None:
            data["suggestion"] = self.suggestion
        return data
