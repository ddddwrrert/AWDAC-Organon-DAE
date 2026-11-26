from dataclasses import dataclass
from ..collaboration.rebuttal import Rebuttal
from ..collaboration.worker_context import context
from ..hdpe.rewrite_intent import RewriteIntent


@dataclass(frozen=True)
class WorkerDecision:
    direction: str
    intent: RewriteIntent | None = None
    rebuttal: Rebuttal | None = None


def prepare(task, parent, capabilities, memory):
    return context(task, parent, capabilities, memory.recent(task, "counterexample"))
