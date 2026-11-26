import unittest
from awdac.collaboration.collaboration_protocol import exchange
from awdac.collaboration.proposal import Proposal
from awdac.collaboration.rebuttal import Rebuttal
from awdac.integration.worker_adapter import WorkerDecision


class Collaboration(unittest.TestCase):
    def test_worker_may_reject(self):
        result = exchange(
            Proposal("local", "small change"),
            WorkerDecision("rewrite", rebuttal=Rebuttal("bottleneck", "rewrite")),
        )
        self.assertEqual(result["worker_direction"], "rewrite")
        self.assertEqual(result["disagreement"]["rebuttal"]["alternative"], "rewrite")
