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

    def test_ablation_generates_artifacts_from_empty_runtime(self):
        with TemporaryDirectory() as directory:
            runtime = Path(directory) / "new-runtime"
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "scripts.run_ablation",
                    "--runtime",
                    str(runtime),
                ],
                cwd=ROOT,
                check=True,
                stdout=subprocess.DEVNULL,
            )
            results = json.loads(
                (runtime / "reports" / "ablation.json").read_text(encoding="utf-8")
            )
            self.assertEqual(list(results), ["baseline", "acu", "hdpe", "awdac"])
            self.assertEqual({row["budget_used"] for row in results.values()}, {2})
            self.assertEqual({row["winner_score"] for row in results.values()}, {3})
            self.assertEqual(results["baseline"]["reports"], [])
            self.assertFalse((runtime / "memory" / "baseline").exists())
            self.assertTrue((runtime / "memory" / "awdac" / "memory.sqlite").is_file())
            for folder in ("evidence", "capabilities", "logs", "reports"):
                self.assertTrue((runtime / folder / "awdac.json").is_file())
            self.assertIsNone(results["acu"]["reports"][0]["worker"]["intent"])
            self.assertEqual(
                results["hdpe"]["reports"][0]["capabilities"]["parent"]["components"],
                [],
            )
