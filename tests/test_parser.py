"""Unit tests for dotenv_doctor.parser."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from dotenv_doctor.parser import is_example_filename, parse_file, parse_text
from dotenv_doctor.rules import run_rules


class TestParser(unittest.TestCase):
    def test_parses_basic_entries_comments_and_blanks(self) -> None:
        text = "# Header comment\n\nAPP_NAME=myapp\nPORT=8080\n"
        env = parse_text(text, path=".env")
        self.assertEqual([e.kind for e in env.entries], ["comment", "blank", "entry", "entry"])
        self.assertEqual(env.as_dict(), {"APP_NAME": "myapp", "PORT": "8080"})

    def test_handles_quoted_values_and_escapes(self) -> None:
        text = (
            'MSG="hello ' + chr(92) + '"world' + chr(92) + '"' + chr(92) + 'nnext"' + chr(10)
            + "RAW='a" + chr(92) + "nb'" + chr(10)
        )
        env = parse_text(text)
        self.assertEqual(env.as_dict()["MSG"], 'hello "world"\nnext')
        self.assertEqual(env.as_dict()["RAW"], "a\\nb")

    def test_preserves_hash_in_url_and_strips_inline_comment(self) -> None:
        text = "URL=https://example.com/#section\nHOST=localhost # local dev\n"
        env = parse_text(text)
        self.assertEqual(env.as_dict()["URL"], "https://example.com/#section")
        self.assertEqual(env.as_dict()["HOST"], "localhost")
        self.assertEqual(env.entries[1].inline_comment, "# local dev")

    def test_detects_export_prefix_and_whitespace_flags(self) -> None:
        text = "export API_HOST = example.com\nTRIM=val   \n"
        env = parse_text(text)
        first, second = env.entries
        self.assertTrue(first.has_export_prefix)
        self.assertTrue(first.space_around_equals)
        self.assertEqual(first.key, "API_HOST")
        self.assertTrue(second.trailing_whitespace)

    def test_detects_unclosed_quote_and_trailing_junk(self) -> None:
        text = 'OPEN="oops\nBAD="ok" junk\n'
        env = parse_text(text)
        self.assertTrue(env.entries[0].has_unclosed_quote)
        self.assertTrue(env.entries[1].trailing_after_quote)

    def test_detects_invalid_lines(self) -> None:
        text = "JUST_A_WORD\n=missing_key\n"
        env = parse_text(text)
        self.assertTrue(all(e.kind == "invalid" for e in env.entries))

    def test_detects_crlf(self) -> None:
        env = parse_text("A=1\r\nB=2\n")
        self.assertTrue(env.entries[0].has_crlf)
        self.assertFalse(env.entries[1].has_crlf)

    def test_strips_utf8_bom_from_text_and_file(self) -> None:
        env = parse_text("\ufeffAPP_NAME=myapp\n", path=".env")
        self.assertEqual(env.as_dict(), {"APP_NAME": "myapp"})
        self.assertEqual(run_rules(env), [])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            path.write_bytes(b"\xef\xbb\xbfAPP_NAME=myapp\n")
            self.assertEqual(parse_file(path).as_dict(), {"APP_NAME": "myapp"})

    def test_example_filename_detection(self) -> None:
        self.assertTrue(is_example_filename(".env.example"))
        self.assertTrue(is_example_filename("config/.env.sample"))
        self.assertTrue(is_example_filename("app.env.template"))
        self.assertFalse(is_example_filename(".env"))
        self.assertFalse(is_example_filename(".env.local"))


if __name__ == "__main__":
    unittest.main()
