from statistics import mean, stdev
from math import sqrt


def describe(values):
    values = tuple(values)
    n = len(values)
    return {
        "n": n,
        "mean": mean(values) if n else None,
        "standard_error": stdev(values) / sqrt(n) if n > 1 else None,
    }
