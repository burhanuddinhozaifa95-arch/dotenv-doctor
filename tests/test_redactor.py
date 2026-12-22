"""Unit tests for dotenv_doctor.redactor."""

from __future__ import annotations

import unittest

from dotenv_doctor.parser import parse_text
from dotenv_doctor.redactor import redact_env_file


class TestRedactor(unittest.TestCase):
    def test_redacts_sensitive_keys_and_preserves_comments(self) -> None:
        raw = (
            "# App config\n"
            "PORT=3000\n"
            "NODE_ENV=development\n"
            "API_KEY=super-secret-value # keep comment\n"
            "DATABASE_URL=postgres://user:pass@localhost/db\n"
            "EMPTY_SECRET=\n"
        )
        redacted = redact_env_file(parse_text(raw))
        self.assertIn("# App config\n", redacted)
        self.assertIn("PORT=3000\n", redacted)
        self.assertIn("NODE_ENV=development\n", redacted)
        self.assertIn("API_KEY=<CHANGE_ME> # keep comment\n", redacted)
        self.assertIn("DATABASE_URL=<CHANGE_ME>\n", redacted)
        self.assertIn("EMPTY_SECRET=\n", redacted)

    def test_redacts_secret_like_value_even_under_neutral_key(self) -> None:
        synthetic_token = "AI" + "za" + ("B" * 35)
        raw = f"CUSTOM_SETTING={synthetic_token}\n"
        redacted = redact_env_file(parse_text(raw))
        self.assertEqual(redacted, "CUSTOM_SETTING=<CHANGE_ME>\n")

    def test_redact_all_replaces_every_non_empty_value(self) -> None:
        raw = "PORT=3000\nHOST=localhost\nEMPTY=\n"
        redacted = redact_env_file(parse_text(raw), placeholder="CHANGE_ME", redact_all=True)
        self.assertEqual(redacted, "PORT=CHANGE_ME\nHOST=CHANGE_ME\nEMPTY=\n")


if __name__ == "__main__":
    unittest.main()
