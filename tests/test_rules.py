"""Unit tests for all built-in lint rules."""

from __future__ import annotations

import unittest

from dotenv_doctor.config import Config
from dotenv_doctor.parser import parse_text
from dotenv_doctor.rules import run_rules


class TestRules(unittest.TestCase):
    def _ids(self, text: str, path: str = ".env", config: Config | None = None) -> list[str]:
        findings = run_rules(parse_text(text, path=path), config=config)
        return [f.rule_id for f in findings]

    def test_syntax_and_key_rules(self) -> None:
        text = (
            "NOT_AN_ASSIGNMENT\n"
            'OPEN="abc\n'
            'JUNK="ok" extra\n'
            "BAD-KEY=1\n"
            "lowerKey=1\n"
        )
        ids = self._ids(text)
        self.assertIn("invalid-line", ids)
        self.assertIn("unclosed-quote", ids)
        self.assertIn("trailing-junk-after-quote", ids)
        self.assertIn("invalid-key", ids)
        self.assertIn("lowercase-key", ids)

    def test_duplicate_key_rule(self) -> None:
        text = "PORT=3000\nHOST=localhost\nPORT=4000\n"
        findings = run_rules(parse_text(text))
        dupes = [f for f in findings if f.rule_id == "duplicate-key"]
        self.assertEqual(len(dupes), 1)
        self.assertEqual(dupes[0].line, 3)

    def test_hygiene_rules(self) -> None:
        text = (
            "SPACED = value\n"
            "TRAIL=ok   \n"
            "WORDS=hello world\n"
            "EMPTY=\n"
        )
        ids = self._ids(text)
        self.assertIn("whitespace-around-equals", ids)
        self.assertIn("trailing-whitespace", ids)
        self.assertIn("unquoted-space", ids)
        self.assertIn("empty-value", ids)

    def test_empty_value_ignored_in_example_file(self) -> None:
        ids = self._ids("API_KEY=\n", path=".env.example")
        self.assertNotIn("empty-value", ids)

    def test_port_out_of_range_is_opt_in(self) -> None:
        rule = "port-out-of-range"
        text = "PORT=0\nDB_PORT=99999\nHTTP_PORT=abc\nREPORT=wrong\n"
        self.assertNotIn(rule, self._ids(text))
        cfg = Config(enabled_rules={rule})
        findings = run_rules(parse_text(text), config=cfg)
        self.assertEqual(
            [(f.line, f.key) for f in findings if f.rule_id == rule],
            [(1, "PORT"), (2, "DB_PORT"), (3, "HTTP_PORT")],
        )

    def test_port_boundaries_and_placeholders(self) -> None:
        rule = "port-out-of-range"
        cfg = Config(enabled_rules={rule})
        for value in ("1", "5432", "65535", "0080", "", "<CHANGE_ME>"):
            with self.subTest(value=value):
                self.assertNotIn(rule, self._ids(f"PORT={value}\n", config=cfg))
        for value in ("65536", "-1", "3.5", "9" * 5000):
            with self.subTest(value=value):
                self.assertIn(rule, self._ids(f"PORT={value}\n", config=cfg))

    def test_opt_in_unsorted_keys_rule(self) -> None:
        text = "Z_KEY=1\nA_KEY=2\n"
        self.assertNotIn("unsorted-keys", self._ids(text))
        cfg = Config(enabled_rules={"unsorted-keys"})
        self.assertIn("unsorted-keys", self._ids(text, config=cfg))

    def test_secret_in_example_rule_flags_synthetic_secret_and_skips_placeholders(self) -> None:
        # Constructed dynamically so secret scanners do not flag test code.
        synthetic_token = "sk" + "-ant-" + ("A1b2" * 7)
        text = (
            f"ANTHROPIC_API_KEY={synthetic_token}\n"
            "SAFE_KEY=your_api_key_here\n"
            "OTHER_KEY=<CHANGE_ME>\n"
        )
        findings = run_rules(parse_text(text, path=".env.example"))
        secrets = [f for f in findings if f.rule_id == "secret-in-example"]
        self.assertEqual(len(secrets), 1)
        self.assertEqual(secrets[0].key, "ANTHROPIC_API_KEY")

    def test_secret_in_example_not_run_on_local_env(self) -> None:
        synthetic_token = "gh" + "p_" + ("AbCd1234" * 4)
        ids = self._ids(f"GITHUB_TOKEN={synthetic_token}\n", path=".env")
        self.assertNotIn("secret-in-example", ids)

    def test_disable_rule_and_ignore_key(self) -> None:
        cfg = Config(disabled_rules={"lowercase-key"}, ignored_keys={"EMPTY"})
        ids = self._ids("lower=1\nEMPTY=\n", config=cfg)
        self.assertEqual(ids, [])


if __name__ == "__main__":
    unittest.main()
