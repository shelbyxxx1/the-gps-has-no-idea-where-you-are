import os
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent
EXPECTED = (
    "Please continue down the footpath; I have checked the gap between the concrete "
    "posts, and your little blue triangle fits comfortably.\n"
).encode("utf-8")


class EntryTests(unittest.TestCase):
    def run_entry(self, environment):
        result = subprocess.run(
            [sys.executable, str(ROOT / "main.py")],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8"))
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr, b"")

    def test_default_output_with_variable_unset(self):
        environment = os.environ.copy()
        environment.pop("MAKEFUN_OUTPUT_DIR", None)
        self.run_entry(environment)
        output = Path("/output/entry.txt").read_bytes()
        self.assertEqual(output, EXPECTED)
        self.assertEqual(output.count(b"\n"), 1)
        line = output[:-1].decode("utf-8")
        self.assertEqual(len(line), 133)
        self.assertTrue(1 <= len(line) <= 200)
        self.assertEqual(line, line.strip())
        self.assertTrue(line.strip())

    def test_custom_output_is_repeatable_and_preserves_directory(self):
        directory = ROOT / ".makefun" / "test-output" / "nested" / "custom"
        directory.mkdir(parents=True, exist_ok=True)
        marker = directory / "keep.txt"
        marker.write_bytes(b"preserve this file\n")
        identity = directory.stat().st_ino
        environment = dict(os.environ, MAKEFUN_OUTPUT_DIR=str(directory))
        for attempt in range(2):
            with self.subTest(attempt=attempt):
                self.run_entry(environment)
                self.assertEqual((directory / "entry.txt").read_bytes(), EXPECTED)
                self.assertEqual(directory.stat().st_ino, identity)
                self.assertEqual(marker.read_bytes(), b"preserve this file\n")

    def test_import_does_not_write_output(self):
        with patch("pathlib.Path.write_text") as write_text:
            runpy.run_path(str(ROOT / "main.py"), run_name="import_check")
        write_text.assert_not_called()

    def test_empty_variable_uses_exact_path_concatenation(self):
        namespace = runpy.run_path(str(ROOT / "main.py"), run_name="import_check")
        with patch.dict(os.environ, {"MAKEFUN_OUTPUT_DIR": ""}):
            with patch("pathlib.Path.mkdir", autospec=True) as mkdir:
                with patch("pathlib.Path.write_text", autospec=True) as write_text:
                    namespace["main"]()
        mkdir.assert_called_once_with(Path("/"), parents=True, exist_ok=True)
        write_text.assert_called_once_with(
            Path("/entry.txt"), EXPECTED.decode("utf-8"), encoding="utf-8", newline="\n"
        )


if __name__ == "__main__":
    unittest.main()
