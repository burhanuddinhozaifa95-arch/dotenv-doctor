"""Unit tests for dotenv_doctor.diff."""

from __future__ import annotations

import unittest

from dotenv_doctor.diff import diff_env_files
from dotenv_doctor.parser import parse_text


class TestDiff(unittest.TestCase):
    def test_reports_missing_empty_and_extra_keys(self) -> None:
        example = parse_text("A=1\nB=2\nC=3\n", path=".env.example")
        target = parse_text("A=ok\nB=\nD=extra\n", path=".env")
        findings = diff_env_files(target, example)
        by_rule = {f.rule_id: f.key for f in findings}
        self.assertEqual(
            by_rule,
            {
                "missing-key": "C",
                "empty-required-key": "B",
                "extra-key": "D",
            },
        )

    def test_respects_ignored_keys(self) -> None:
        example = parse_text("A=1\nB=2\n", path=".env.example")
        target = parse_text("A=1\nC=3\n", path=".env")
        findings = diff_env_files(target, example, ignored_keys={"B", "C"})
        self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
