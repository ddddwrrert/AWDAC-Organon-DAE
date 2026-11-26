import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from awdac.integration.evaluation_adapter import native_evidence
from awdac.integration.organon_adapter import inspect_run
from awdac.memory.memory_index import Memory
from scripts.run_awdac import demo


class Integration(unittest.TestCase):
    def test_memory_round_trip(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            result = demo(root)
            memory = Memory(root / "memory.sqlite")
            saved = memory.recent("mock-prefix-sum", "experiment")
            self.assertEqual(saved[0]["id"], result["reports"][-1]["id"])
            self.assertEqual(len(memory.recent("mock-prefix-sum", "program")), 2)

    def test_native_artifact_mapping(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "budget.json").write_text('{"max": 100}')
            (root / "population.jsonl").write_text(
                json.dumps({"id": "c000001", "fitness": 2})
            )
            for name in ("c000000", "c000001", "invalid"):
                (root / "candidates" / name).mkdir(parents=True)
            self.assertEqual(inspect_run(root)["budget"]["used"], 1)

    def test_native_timeout_is_not_overwritten_by_correctness(self):
        evaluation = native_evidence(
            {"metrics": {"timeout": True, "is_correct": True}}, {}
        )
        self.assertIs(evaluation["run_ok"], False)
        self.assertEqual(evaluation["rows"], [])
