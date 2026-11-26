def entry(intent, validation):
    if intent:
        return (
            "algorithm",
            {"design": intent.design.mechanism, "evidence": validation["status"]},
        )
