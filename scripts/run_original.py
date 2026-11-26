import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from awdac.collaboration.proposal import Proposal
from awdac.collaboration.rebuttal import Rebuttal
from awdac.hdpe.algorithm_design import AlgorithmDesign
from awdac.hdpe.hypothesis import Hypothesis
from awdac.hdpe.observation import Observation
from awdac.hdpe.rewrite_intent import RewriteIntent
from awdac.integration.event_listener import Listener
from awdac.integration.organon_adapter import (
    inspect_run,
    load_config,
    native_candidate,
    native_population,
    native_snapshot,
)
from awdac.integration.worker_adapter import WorkerDecision
from awdac.memory.memory_index import Memory
from scripts.run_awdac import ROOT


def native_bridge(action, payload, *, replay=False):
    root = Path(payload["root"]).resolve()
    task = Path(payload["task"]).resolve()
    if root != task / "run":
        raise ValueError("run must be the native task's run directory")
    scope = {"task": str(task), "run": str(root), "protocol": "native-aggregate"}
    config = load_config(ROOT / "awdac" / "config")
    config["budget"]["cache_certified_mock"] = False
    listener = Listener(
        Memory(
            os.environ.get(
                "AWDAC_REPLAY_MEMORY" if replay else "AWDAC_MEMORY",
                ROOT
                / "runtime"
                / "memory"
                / ("replay.sqlite" if replay else "native.sqlite"),
            )
        ),
        config,
    )
    rows = native_population(root)
    if action == "agent":
        from awdac.integration.agent_session_adapter import prepare

        context = prepare(str(task), rows, listener.memory)
        return {
            "population": context["population"][-10:],
            "total_candidates": len(rows),
            "experiments": [
                {
                    key: report[key]
                    for key in ("id", "diagnosis", "native_evaluation", "hypothesis")
                    if key in report
                }
                for report in context["experiments"][:3]
            ],
        }

    parent = native_candidate(task, root, payload["parent"], scope)
    if action == "context":
        agent, worker = listener.contexts(str(task), parent, rows)
        return {
            "parent_fitness": parent["evaluation"]["fitness"],
            "capabilities": worker["capabilities"],
            "native_budget": native_snapshot(root),
            "recent_failures": [
                row["diagnosis"] for row in worker["counterexamples"][:3]
            ],
            "population_size": len(agent["population"]),
        }

    child = native_candidate(
        task, root, payload["child"], scope, fitness=payload.get("fitness")
    )
    provided = payload.get("decision")
    worker = None
    if isinstance(provided, dict) and isinstance(provided.get("direction"), str):
        reason, alternative = provided.get("reason"), provided.get("alternative")
        rebuttal = (
            Rebuttal(reason, alternative)
            if isinstance(reason, str) and isinstance(alternative, str)
            else None
        )
        mode, mechanism = provided.get("mode"), provided.get("mechanism")
        intent = None
        if mode in ("local", "refactor", "radical") and isinstance(mechanism, str):
            prediction = provided.get("prediction")
            hypothesis = (
                Hypothesis(
                    Observation("Worker interpretation of parent", parent["id"]),
                    prediction,
                )
                if isinstance(prediction, str)
                else None
            )
            intent = RewriteIntent(mode, AlgorithmDesign(mechanism, ()), hypothesis)
        worker = WorkerDecision(provided["direction"], intent=intent, rebuttal=rebuttal)
    supplied = payload.get("proposal")
    proposal = (
        Proposal(supplied, "Existing Organon mutation instruction")
        if supplied
        else None
    )
    budget = native_snapshot(root)
    return listener.evaluated(
        task=str(task),
        identifier=child["id"],
        parent=parent,
        child=child,
        scope=scope,
        proposal=proposal,
        worker=worker,
        native_budget={key: budget[key] for key in ("used", "limit", "unit")},
    )


def main():
    parser = argparse.ArgumentParser(
        description="Read native Organon output or launch an explicit command"
    )
    parser.add_argument("--inspect-run", type=Path)
    parser.add_argument("--replay-run", type=Path)
    parser.add_argument("--agent-context", type=Path)
    parser.add_argument("--bridge", choices=("context", "evaluated", "agent"))
    parser.add_argument(
        "command", nargs="*", help="native launcher and its arguments after --"
    )
    args = parser.parse_args()
    if args.bridge:
        value = native_bridge(args.bridge, json.load(sys.stdin))
    elif args.agent_context:
        task = args.agent_context.resolve()
        value = native_bridge("agent", {"task": str(task), "root": str(task / "run")})
    elif args.replay_run:
        root = args.replay_run.resolve()
        value = []
        for row in native_population(root):
            if row.get("parent"):
                value.append(
                    native_bridge(
                        "evaluated",
                        {
                            "root": str(root),
                            "task": str(root.parent),
                            "parent": row["parent"],
                            "child": row["id"],
                            "fitness": row.get("fitness"),
                        },
                        replay=True,
                    )
                )
    elif args.inspect_run:
        value = inspect_run(args.inspect_run)
    elif args.command:
        return subprocess.call(args.command, cwd=ROOT / "Organon_original")
    else:
        parser.error("supply a read mode or a native command")
    print(json.dumps(value, ensure_ascii=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
