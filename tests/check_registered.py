import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class BuildRegisteredTest(unittest.TestCase):
    def test_generated_entries_and_exclusions(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = pathlib.Path(tmp) / "registered.tsv"
            command = [sys.executable, str(ROOT / "tools/build_registered.py"),
                       str(ROOT / "tests/registered-input.csv"), "--output", str(output)]
            log = subprocess.check_output(command, encoding="utf-8")
            expected = (
                "架空株式会社南\t株式会社\tmiddle\t架空株式会社南\n"
                "株式会社架空製図　北\t株式会社\tprefix\t架空製図　北\n"
                "特定非営利活動法人架空 研究会\t特定非営利活動法人\tprefix\t架空 研究会\n"
            ).encode()
            self.assertEqual(output.read_bytes(), expected)
            self.assertEqual(subprocess.check_output(command, encoding="utf-8"), log)
            for line in ("A: 7", "B: 2", "missing_display: 1", "法人格の位置が決まらない: 2",
                         "collision: 1", "duplicate: 1", "registered: 3"):
                self.assertIn(line, log.splitlines())
            self.assertEqual(output.read_bytes(), expected)


if __name__ == "__main__":
    unittest.main()
