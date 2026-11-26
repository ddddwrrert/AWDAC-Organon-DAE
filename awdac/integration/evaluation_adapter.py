from copy import deepcopy
from ..budget.result_reuse import resolve


def observe(scope, evaluation, source, cache, deterministic=False):
    result = deepcopy(evaluation)
    result["scope"] = scope
    resolve(cache, source, scope, deterministic, result)
    return result


def native_evidence(raw, scope):
    metrics = raw.get("metrics") or {}
    judge = metrics.get("judge_result")
    compile_ok = False if judge == "COMPILATION_ERROR" else None
    run_ok = (
        False
        if raw.get("timeout")
        or metrics.get("timeout")
        or judge
        in {
            "TIME_LIMIT_EXCEEDED",
            "RUNTIME_ERROR",
            "MEMORY_LIMIT_EXCEEDED",
        }
        else None
    )
    output_ok = metrics.get("is_correct")
    if not isinstance(output_ok, bool):
        output_ok = None
    if judge == "ACCEPTED":
        compile_ok, run_ok, output_ok = True, True, True
    elif judge in {"WRONG_ANSWER", "PRESENTATION_ERROR"}:
        compile_ok, run_ok, output_ok = True, True, False
    elif compile_ok is None and run_ok is None and output_ok is True:
        compile_ok, run_ok = True, True
    return {
        "scope": scope,
        "rows": [],
        "fitness": raw.get("fitness"),
        "compile_ok": compile_ok,
        "run_ok": run_ok,
        "output_ok": output_ok,
        "judge_result": judge,
        "runtime_seconds": metrics.get("max_execution_time_sec"),
    }
