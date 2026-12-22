"""End-to-end CLI tests for dotenv-doctor."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from dotenv_doctor.cli import main


class TestCLI(unittest.TestCase):
    def _run(self, args: list[str]) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(args)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_rules_command(self) -> None:
        code, out, _ = self._run(["rules"])
        self.assertEqual(code, 0)
        self.assertIn("duplicate-key", out)
        self.assertIn("secret-in-example", out)

    def test_lint_json_and_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env_path = Path(tmp) / ".env"
            env_path.write_text("PORT=3000\nPORT=4000\n", encoding="utf-8")
            code, out, _ = self._run(["lint", str(env_path), "--format", "json"])
            self.assertEqual(code, 1)
            data = json.loads(out)
            self.assertEqual(data["summary"]["errors"], 1)

    def test_diff_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            example = Path(tmp) / ".env.example"
            target = Path(tmp) / ".env"
            example.write_text("A=1\nB=2\n", encoding="utf-8")
            target.write_text("A=1\n", encoding="utf-8")
            code, out, _ = self._run(["diff", str(target), str(example)])
            self.assertEqual(code, 1)
            self.assertIn("missing-key", out)

    def test_redact_and_fix_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / ".env"
            out_file = Path(tmp) / ".env.example"
            src.write_text("HOST = localhost   \nAPI_SECRET=topsecret\n", encoding="utf-8")

            code, _, _ = self._run(["redact", str(src), "-o", str(out_file)])
            self.assertEqual(code, 0)
            self.assertIn("API_SECRET=<CHANGE_ME>", out_file.read_text(encoding="utf-8"))

            dry_code, dry_out, _ = self._run(["fix", str(src)])
            self.assertEqual(dry_code, 1)
            self.assertIn("would make", dry_out)

            write_code, _, _ = self._run(["fix", "--write", str(src)])
            self.assertEqual(write_code, 0)
            self.assertEqual(
                src.read_text(encoding="utf-8"),
                "HOST=localhost\nAPI_SECRET=topsecret\n",
            )


if __name__ == "__main__":
    unittest.main()
