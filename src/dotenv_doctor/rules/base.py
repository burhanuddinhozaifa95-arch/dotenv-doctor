"""Base class for dotenv-doctor lint rules."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import EnvFile, Finding, Severity


class Rule(ABC):
    """Interface implemented by every lint rule."""

    rule_id: str
    default_severity: Severity
    description: str
    default_enabled: bool = True

    @abstractmethod
    def check(self, env_file: EnvFile) -> list[Finding]:
        """Inspect an EnvFile and return any findings."""
