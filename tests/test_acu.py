import unittest
from awdac.acu.capability_profiler import profile


class ACU(unittest.TestCase):
    def test_source_is_not_performance_evidence(self):
        source = "def solve(x):\n    return sum(x)"
        component = profile(source)["components"][0]
        self.assertEqual(component["calls"], ["sum"])
        self.assertEqual(component["status"], "hypothesized")
        self.assertEqual(
            profile(source, observations=[("solve", 1)])["components"][0]["status"],
            "observed",
        )
        self.assertEqual(
            profile(source, controls=[("solve", 1)])["components"][0]["status"],
            "validated",
        )
        self.assertIsNotNone(profile("def !")["error"])
