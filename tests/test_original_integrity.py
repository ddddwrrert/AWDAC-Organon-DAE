import unittest
from pathlib import Path
from awdac.integration.organon_adapter import manifest
from scripts.run_awdac import ROOT


class Integrity(unittest.TestCase):
    def test_original_matches_copy(self):
        upstream = Path("D:/RSI/Organon（原）")
        if not upstream.is_dir():
            self.skipTest("Original checkout unavailable")
        original = manifest(upstream)
        self.assertIn("plugins/dsh-evolve-loop/src/providers/loop.js", original)
        self.assertEqual(original, manifest(ROOT / "Organon_original"))
