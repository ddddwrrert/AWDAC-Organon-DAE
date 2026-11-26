import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.run_awdac import ROOT


class EndToEnd(unittest.TestCase):
    def test_mock_cli(self):
        with TemporaryDirectory() as directory:
            report = Path(directory) / "reports" / "mock.json"
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "scripts.run_awdac",
                    "--output",
                    str(report),
                ],
                cwd=ROOT,
                check=True,
            )
            result = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(result["budget_used"], 2)
            self.assertEqual(len(result["reports"]), 2)
            first = result["reports"][0]
            self.assertGreater(first["seed_evidence"]["uncertainty"]["mean"], 0)
            self.assertEqual(first["worker"]["intent"]["mode"], "radical")
            self.assertEqual(first["budget"]["awdac_evaluations"], 0)
            self.assertEqual(first["budget"]["awdac_llm_calls"], 0)
