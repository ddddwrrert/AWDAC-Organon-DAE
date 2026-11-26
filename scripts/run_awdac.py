import argparse
import json
from pathlib import Path
from uuid import uuid4

from awdac.collaboration.proposal import Proposal
from awdac.collaboration.rebuttal import Rebuttal
from awdac.hdpe.algorithm_design import AlgorithmDesign
from awdac.hdpe.hypothesis import Hypothesis
from awdac.hdpe.observation import Observation
from awdac.hdpe.rewrite_intent import RewriteIntent
from awdac.integration.event_listener import Listener
from awdac.integration.organon_adapter import load_config, run
from awdac.integration.worker_adapter import WorkerDecision
from awdac.memory.memory_index import Memory

ROOT = Path(__file__).resolve().parents[1]


class MockBackend:
    """Deterministic fixture backend. It owns proposals, evaluation and survival."""

    def run(self, observer):
        task = "mock-prefix-sum"
        scope = {
            "task": task,
            "evaluator": "mock-v1",
            "environment": "python-integers",
            "inputs": "range-v1",
            "seeds": [8, 12, 20],
            "protocol": "mock-v1",
            "purpose": "formal",
        }
        parent = {
            "id": "baseline",
            "source": "def solve(n):\n    return sum(range(n))\n",
        }
        parent["evaluation"] = self.evaluate(parent["source"], scope, linear=True)
        reports = []
        run_id = uuid4().hex
        for round_number in (1, 2):
            if observer:
                observer.contexts(task, parent, [{"id": parent["id"]}])
            proposal = Proposal("Tune iteration", "Baseline iterates over all integers")
            intent = RewriteIntent(
                "radical",
                AlgorithmDesign("Closed form", ("solve",)),
                Hypothesis(
                    Observation("Baseline scans the range", parent["id"]),
                    "Score improves with constant work",
                ),
            )
            worker = WorkerDecision(
                "Use a formula",
                intent,
                Rebuttal("Iteration is avoidable", "Closed form"),
            )
            child = {
                "id": f"{run_id}-{round_number}",
                "source": "def solve(n):\n    return n * (n - 1) // 2\n",
            }
            child["evaluation"] = self.evaluate(child["source"], scope, linear=False)
            if observer:
                reports.append(
                    observer.evaluated(
                        task=task,
                        identifier=child["id"],
                        parent=parent,
                        child=child,
                        scope=scope,
                        proposal=proposal,
                        worker=worker,
                        native_budget={
                            "used": round_number,
                            "limit": 100,
                            "unit": "candidate_attempt",
                        },
                    )
                )
            if sum(row["score"] for row in child["evaluation"]["rows"]) > sum(
                row["score"] for row in parent["evaluation"]["rows"]
            ):
                parent = child
        return {
            "backend": "mock",
            "budget_used": 2,
            "winner": parent["id"],
            "winner_score": sum(row["score"] for row in parent["evaluation"]["rows"]),
            "reports": reports,
        }

    @staticmethod
    def evaluate(source, scope, *, linear):
        namespace = {}
        exec(compile(source, "<mock-fixture>", "exec"), namespace)
        rows = []
        for seed in scope["seeds"]:
            feasible = namespace["solve"](seed) == sum(range(seed))
            rows.append(
                {
                    "seed": seed,
                    "feasible": feasible,
                    "score": (1 / seed if linear else 1.0) if feasible else 0.0,
                    "features": {"size": seed},
                }
            )
        return {
            "scope": scope,
            "rows": rows,
            "compile_ok": True,
            "run_ok": True,
            "output_ok": all(row["feasible"] for row in rows),
        }


def demo(directory, overrides=None):
    config = load_config(ROOT / "awdac" / "config")
    switches = dict(overrides or {})
    if not switches.pop("enabled", True):
        return run(MockBackend(), None)
    config["awdac"].update(switches)
    return run(MockBackend(), Listener(Memory(directory / "memory.sqlite"), config))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", type=Path, default=ROOT / "runtime" / "reports" / "mock.json"
    )
    parser.add_argument("--memory-dir", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    memory_dir = args.memory_dir
    if memory_dir is None:
        memory_dir = (
            args.output.parent.parent / "memory"
            if args.output.parent.name == "reports"
            else args.output.parent / "memory"
        )
    result = demo(memory_dir)
    args.output.write_text(
        json.dumps(result, indent=2, allow_nan=False), encoding="utf-8"
    )
    print(
        f"mock: {result['budget_used']}/100 attempts, {len(result['reports'])} reports"
    )


if __name__ == "__main__":
    main()
