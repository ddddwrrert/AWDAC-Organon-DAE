from math import isfinite


def index(rows):
    indexed = {}
    for row in rows:
        seed = row["seed"]
        if seed in indexed:
            raise ValueError(f"duplicate seed: {seed}")
        score = row.get("score")
        indexed[seed] = {
            **row,
            "score": (
                score
                if isinstance(score, (int, float))
                and not isinstance(score, bool)
                and isfinite(score)
                else None
            ),
        }
    return indexed
