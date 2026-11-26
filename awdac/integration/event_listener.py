from ..acu.capability_report import report as capabilities
from ..budget import budget_tracker, cost_report
from ..budget.evaluation_cache import EvaluationCache
from ..budget.result_reuse import resolve
from ..collaboration.collaboration_protocol import exchange
from ..hdpe.validation_report import validate
from ..memory import (
    program_store,
    algorithm_store,
    experiment_store,
    counterexample_store,
)
from ..regression.failure_classifier import classify
from ..reporting import agent_report, worker_report, experiment_report
from ..seed_evidence.evidence_packet import build
from . import (
    agent_session_adapter,
    worker_adapter,
    population_adapter,
    evaluation_adapter,
)


class Listener:
    def __init__(self, memory, config):
        self.memory = memory
        self.config = config
        self.cache = EvaluationCache()

    def _capabilities(self, source):
        if self.config["awdac"]["acu"]:
            return capabilities(source)
        return {"error": None, "components": []}

    def contexts(self, task, parent, population):
        return (
            agent_session_adapter.prepare(
                task, population_adapter.observe(population), self.memory
            ),
            worker_adapter.prepare(
                task, parent, self._capabilities(parent["source"]), self.memory
            ),
        )

    def cached_evidence(self, source, scope, deterministic):
        return resolve(self.cache, source, scope, deterministic)

    def evaluated(
        self, *, task, identifier, parent, child, scope, proposal, worker, native_budget
    ):
        before = self._capabilities(parent["source"])
        after = self._capabilities(child["source"])
        evaluation = evaluation_adapter.observe(
            scope,
            child["evaluation"],
            child["source"],
            self.cache,
            self.config["budget"]["cache_certified_mock"],
        )
        packet = build(
            parent["evaluation"],
            evaluation,
            self.config["evidence"]["direction"],
            self.config["evidence"]["features"],
        )
        diagnostic = classify(
            evaluation, packet, before, after, self.config["evidence"]["tolerance"]
        )
        intent = worker.intent if worker and self.config["awdac"]["hdpe"] else None
        validation = validate(intent, packet)
        decisions = exchange(proposal, worker)
        budget = cost_report.report(budget_tracker.snapshot(**native_budget))
        result = experiment_report.report(
            identifier,
            agent_report.report(decisions),
            worker_report.report(decisions, intent),
            packet,
            diagnostic,
            validation,
            budget,
        )
        result["capabilities"] = {"parent": before, "child": after}
        if "fitness" in evaluation:
            parent_fitness = parent["evaluation"].get("fitness")
            child_fitness = evaluation["fitness"]
            delta = (
                child_fitness - parent_fitness
                if child_fitness is not None and parent_fitness is not None
                else None
            )
            result["native_evaluation"] = {
                "parent_fitness": parent_fitness,
                "child_fitness": child_fitness,
                "fitness_delta": delta,
                "judge_result": evaluation["judge_result"],
                "runtime_seconds": evaluation["runtime_seconds"],
            }
            if diagnostic["primary"] == "unknown" and delta is not None and delta < 0:
                diagnostic["primary"] = "native_fitness_regression"
        records = [
            program_store.entry(child["source"], evaluation),
            algorithm_store.entry(intent, validation),
            counterexample_store.entry(diagnostic, packet),
            experiment_store.entry(result),
        ]
        self.memory.write(
            task, identifier, [entry for entry in records if entry is not None]
        )
        return result
