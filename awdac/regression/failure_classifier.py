from . import compile_checker, execution_checker, output_checker, score_regression
from .capability_regression import missing


def classify(evaluation, packet, before, after, tolerance):
    checks = {
        "compile": compile_checker.check(evaluation),
        "run": execution_checker.check(evaluation),
        "output": output_checker.check(evaluation),
    }
    primary = next((key for key, value in checks.items() if value is False), None)
    if primary is None and score_regression.check(packet, tolerance):
        primary = "performance"
    if primary is None and (None in checks.values() or not packet["uncertainty"]["n"]):
        primary = "unknown"
    return {
        "primary": primary,
        "checks": checks,
        "missing_symbols": missing(before, after),
    }
