import unittest
from awdac.budget.evaluation_cache import EvaluationCache
from awdac.budget.result_reuse import REQUIRED, resolve
from awdac.budget.budget_tracker import snapshot


class Budget(unittest.TestCase):
    def test_cache_requires_full_identity(self):
        cache = EvaluationCache()
        scope = dict.fromkeys(REQUIRED, "v1")
        result = {"compile_ok": True, "run_ok": True, "output_ok": True}
        resolve(cache, "source", scope, True, result)
        self.assertEqual(resolve(cache, "source", scope, True), result)
        self.assertIsNone(resolve(cache, "source", {**scope, "purpose": "probe"}, True))
        self.assertIsNone(resolve(cache, "source", scope, False))
        self.assertEqual(snapshot(2, 100, "candidate_attempt")["remaining"], 98)
