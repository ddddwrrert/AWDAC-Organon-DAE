import unittest
from awdac.seed_evidence.evidence_packet import build


class Seeds(unittest.TestCase):
    def test_pair_and_normalize(self):
        parent = {
            "scope": "task",
            "rows": [
                {"seed": 1, "score": 2, "feasible": True},
                {"seed": 2, "score": 4, "feasible": True},
            ],
        }
        child = {"scope": "task", "rows": [{"seed": 2, "score": 6, "feasible": True}]}
        result = build(parent, child)
        self.assertEqual(result["parent_unpaired"], [1])
        self.assertEqual(result["pairs"][0]["child_z"], 3)
        self.assertEqual(result["uncertainty"]["mean"], 2)
        self.assertFalse(build(parent, {**child, "scope": "different"})["pairs"])
