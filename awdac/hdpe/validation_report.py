def validate(intent, packet):
    hypothesis = intent.hypothesis if intent else None
    delta = packet["uncertainty"]["mean"]
    if hypothesis is None or delta is None:
        return {"status": "unknown", "paired_mean": delta}
    return {
        "status": (
            "consistent" if delta > hypothesis.expected_min_delta else "inconsistent"
        ),
        "paired_mean": delta,
        "threshold": hypothesis.expected_min_delta,
        "scope": "descriptive comparison",
    }
