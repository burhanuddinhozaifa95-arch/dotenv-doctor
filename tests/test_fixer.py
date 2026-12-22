"""Unit tests for dotenv_doctor.fixer."""

from __future__ import annotations

import unittest

from dotenv_doctor.fixer import fix_env_file
from dotenv_doctor.parser import parse_text


class TestFixer(unittest.TestCase):
    def test_normalizes_spacing_and_crlf(self) -> None:
        raw = "HOST = localhost   \r\nPORT=8080\n"
        result = fix_env_file(parse_text(raw))
        self.assertTrue(result.modified)
        self.assertEqual(result.content, "HOST=localhost\nPORT=8080\n")

    def test_sorts_keys_keeping_comments_attached(self) -> None:
        raw = "# Z section\nZ_KEY=1\n# A section\nA_KEY=2\n"
        result = fix_env_file(parse_text(raw), sort_keys=True)
        self.assertTrue(result.modified)
        self.assertEqual(result.content, "# A section\nA_KEY=2\n# Z section\nZ_KEY=1\n")

    def test_clean_file_is_unmodified(self) -> None:
        raw = "A_KEY=1\nB_KEY=2\n"
        result = fix_env_file(parse_text(raw), sort_keys=True)
        self.assertFalse(result.modified)
        self.assertEqual(result.content, raw)


if __name__ == "__main__":
    unittest.main()
