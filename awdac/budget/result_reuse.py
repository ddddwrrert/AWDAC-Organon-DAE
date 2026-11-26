from .evaluation_cache import fingerprint

REQUIRED = (
    "task",
    "evaluator",
    "environment",
    "inputs",
    "seeds",
    "protocol",
    "purpose",
)


def resolve(cache, source, conditions, deterministic, evaluation=None):
    if deterministic is not True or not all(conditions.get(key) for key in REQUIRED):
        return None
    key = fingerprint(source, conditions)
    if evaluation is None:
        return cache.get(key)
    if all(
        evaluation.get(name) is True for name in ("compile_ok", "run_ok", "output_ok")
    ):
        cache.put(key, evaluation)
    return None
