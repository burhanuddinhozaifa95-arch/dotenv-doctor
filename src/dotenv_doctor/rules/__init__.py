"""Rule registry and execution engine."""

from __future__ import annotations

from ..config import Config
from ..models import EnvFile, Finding
from .base import Rule
from .duplicates import DuplicateKeyRule
from .hygiene import (
    EmptyValueRule,
    TrailingWhitespaceRule,
    UnquotedSpaceRule,
    WhitespaceAroundEqualsRule,
)
from .keys import InvalidKeyRule, LowercaseKeyRule, UnsortedKeysRule
from .ports import PortOutOfRangeRule
from .secrets import SecretInExampleRule
from .syntax import InvalidLineRule, TrailingJunkAfterQuoteRule, UnclosedQuoteRule

ALL_RULES: tuple[Rule, ...] = (
    InvalidLineRule(),
    UnclosedQuoteRule(),
    TrailingJunkAfterQuoteRule(),
    InvalidKeyRule(),
    DuplicateKeyRule(),
    WhitespaceAroundEqualsRule(),
    TrailingWhitespaceRule(),
    UnquotedSpaceRule(),
    EmptyValueRule(),
    LowercaseKeyRule(),
    UnsortedKeysRule(),
    PortOutOfRangeRule(),
    SecretInExampleRule(),
)


def active_rules(config: Config | None = None) -> list[Rule]:
    """Return rules enabled under the provided configuration."""
    cfg = config or Config()
    selected: list[Rule] = []
    for rule in ALL_RULES:
        if rule.rule_id in cfg.disabled_rules:
            continue
        if rule.default_enabled or rule.rule_id in cfg.enabled_rules:
            selected.append(rule)
    return selected


def run_rules(env_file: EnvFile, config: Config | None = None) -> list[Finding]:
    """Run all active lint rules against an EnvFile and sort findings by line."""
    cfg = config or Config()
    findings: list[Finding] = []
    for rule in active_rules(cfg):
        for finding in rule.check(env_file):
            if finding.key and finding.key in cfg.ignored_keys:
                continue
            findings.append(finding)
    findings.sort(key=lambda item: (item.path, item.line, item.rule_id))
    return findings


__all__ = ["ALL_RULES", "Rule", "active_rules", "run_rules"]
