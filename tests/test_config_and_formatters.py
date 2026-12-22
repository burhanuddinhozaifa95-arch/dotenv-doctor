"""Unit tests for dotenv_doctor.config and formatters."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from dotenv_doctor.config import load_config
from dotenv_doctor.formatters import format_findings
from dotenv_doctor.models import Finding, Severity


class TestConfigAndFormatters(unittest.TestCase):
    def test_loads_json_config_and_merges_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / ".dotenv-doctor.json"
            cfg_path.write_text(
                json.dumps(
                    {
                        "disable": ["lowercase-key"],
                        "enable": ["unsorted-keys"],
                        "ignore-keys": ["DEBUG"],
                        "fail-on": "warning",
                    }
                ),
                encoding="utf-8",
            )
            cfg = load_config(cwd=Path(tmp))
            self.assertEqual(cfg.disabled_rules, {"lowercase-key"})
            self.assertEqual(cfg.enabled_rules, {"unsorted-keys"})
            self.assertEqual(cfg.ignored_keys, {"DEBUG"})
            self.assertEqual(cfg.fail_on, Severity.WARNING)

            merged = cfg.merge_overrides(enable=["lowercase-key"], fail_on="error")
            self.assertNotIn("lowercase-key", merged.disabled_rules)
            self.assertIn("lowercase-key", merged.enabled_rules)
            self.assertEqual(merged.fail_on, Severity.ERROR)

    def test_formatters_output_valid_text_json_and_github(self) -> None:
        findings = [
            Finding(
                rule_id="duplicate-key",
                severity=Severity.ERROR,
                path=".env",
                line=4,
                key="PORT",
                message="Duplicate key 'PORT'.",
                suggestion="Remove one definition.",
            )
        ]
        text_out = format_findings(findings, "text")
        self.assertIn("duplicate-key", text_out)
        self.assertIn("1 error(s)", text_out)

        parsed = json.loads(format_findings(findings, "json"))
        self.assertEqual(parsed["summary"]["errors"], 1)
        self.assertEqual(parsed["findings"][0]["rule_id"], "duplicate-key")

        gh_out = format_findings(findings, "github")
        self.assertEqual(
            gh_out,
            "::error file=.env,line=4,title=duplicate-key::Duplicate key 'PORT'.",
        )


if __name__ == "__main__":
    unittest.main()
