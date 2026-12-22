"""Configuration loader supporting JSON files and pyproject.toml."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .models import Severity

DEFAULT_CONFIG_FILENAMES = (".dotenv-doctor.json",)


@dataclass
class Config:
    """Runtime configuration for dotenv-doctor."""

    disabled_rules: set[str] = field(default_factory=set)
    enabled_rules: set[str] = field(default_factory=set)
    ignored_keys: set[str] = field(default_factory=set)
    fail_on: Severity = Severity.ERROR

    def merge_overrides(
        self,
        *,
        disable: list[str] | None = None,
        enable: list[str] | None = None,
        ignore_keys: list[str] | None = None,
        fail_on: str | None = None,
    ) -> Config:
        """Return a new Config with CLI flags merged on top."""
        merged_disable = set(self.disabled_rules)
        merged_enable = set(self.enabled_rules)
        merged_ignore = set(self.ignored_keys)

        if disable:
            merged_disable.update(disable)
            merged_enable.difference_update(disable)
        if enable:
            merged_enable.update(enable)
            merged_disable.difference_update(enable)
        if ignore_keys:
            merged_ignore.update(ignore_keys)

        resolved_fail_on = Severity(fail_on) if fail_on else self.fail_on
        return Config(
            disabled_rules=merged_disable,
            enabled_rules=merged_enable,
            ignored_keys=merged_ignore,
            fail_on=resolved_fail_on,
        )


def _from_mapping(data: dict[str, object]) -> Config:
    def _str_set(key: str) -> set[str]:
        raw = data.get(key)
        if isinstance(raw, list):
            return {str(item) for item in raw}
        return set()

    fail_raw = data.get("fail-on", data.get("fail_on", "error"))
    fail_on = Severity(str(fail_raw).lower())
    return Config(
        disabled_rules=_str_set("disable") | _str_set("disabled_rules"),
        enabled_rules=_str_set("enable") | _str_set("enabled_rules"),
        ignored_keys=_str_set("ignore-keys") | _str_set("ignored_keys"),
        fail_on=fail_on,
    )


def _load_pyproject(path: Path) -> Config | None:
    try:
        import tomllib
    except ModuleNotFoundError:  # pragma: no cover - Python 3.10 fallback
        return None

    with path.open("rb") as handle:
        data = tomllib.load(handle)

    tool_cfg = data.get("tool", {})
    if not isinstance(tool_cfg, dict):
        return None
    section = tool_cfg.get("dotenv-doctor")
    if not isinstance(section, dict):
        return None
    return _from_mapping(section)


def load_config(path: str | Path | None = None, *, cwd: Path | None = None) -> Config:
    """Load config from an explicit path, .dotenv-doctor.json, or pyproject.toml."""
    if path is not None:
        cfg_path = Path(path)
        if cfg_path.name == "pyproject.toml":
            loaded = _load_pyproject(cfg_path)
            return loaded if loaded is not None else Config()
        with cfg_path.open("r", encoding="utf-8") as handle:
            raw = json.load(handle)
        if not isinstance(raw, dict):
            raise ValueError(f"Config file {cfg_path} must contain a JSON object.")
        return _from_mapping(raw)

    base = cwd or Path.cwd()
    for name in DEFAULT_CONFIG_FILENAMES:
        candidate = base / name
        if candidate.is_file():
            with candidate.open("r", encoding="utf-8") as handle:
                raw = json.load(handle)
            if not isinstance(raw, dict):
                raise ValueError(f"Config file {candidate} must contain a JSON object.")
            return _from_mapping(raw)

    pyproject = base / "pyproject.toml"
    if pyproject.is_file():
        loaded = _load_pyproject(pyproject)
        if loaded is not None:
            return loaded

    return Config()
