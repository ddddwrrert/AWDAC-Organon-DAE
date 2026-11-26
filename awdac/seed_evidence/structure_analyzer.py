from collections import Counter


def summarize(rows):
    return dict(
        Counter(
            (
                "missing"
                if item["delta"] is None
                else (
                    "tie"
                    if item["delta"] == 0
                    else "gain" if item["delta"] > 0 else "loss"
                )
            )
            for item in rows
        )
    )
