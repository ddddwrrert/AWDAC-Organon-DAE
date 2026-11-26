from .capability_profiler import profile


def report(source):
    result = profile(source)
    return {
        **result,
        "scope": "static Python structure; performance requires independent evidence",
    }
