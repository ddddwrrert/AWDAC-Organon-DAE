from dataclasses import asdict
from .disagreement import record


def exchange(proposal, worker):
    return {
        "proposal": asdict(proposal) if proposal else None,
        "worker_direction": worker.direction if worker else None,
        "disagreement": record(proposal, worker.rebuttal if worker else None),
    }
