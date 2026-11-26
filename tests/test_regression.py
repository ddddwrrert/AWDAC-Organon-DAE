import unittest
from awdac.regression.failure_classifier import classify


class Regression(unittest.TestCase):
    def test_failure_priority(self):
        profile = {"error": None, "components": []}
        packet = {"uncertainty": {"mean": -1, "n": 1}}
        flags = {"compile_ok": False, "run_ok": False, "output_ok": False}
        self.assertEqual(
            classify(flags, packet, profile, profile, 0)["primary"], "compile"
        )
        flags = dict.fromkeys(flags, True)
        self.assertEqual(
            classify(flags, packet, profile, profile, 0)["primary"], "performance"
        )
