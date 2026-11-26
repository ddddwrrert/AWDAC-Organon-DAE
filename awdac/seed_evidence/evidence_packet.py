from .instance_features import features
from .parent_child_diff import pair
from .score_normalizer import standardizer
from .seed_profiler import index
from .structure_analyzer import summarize
from .uncertainty import describe


def build(parent, child, direction=1, expected=()):
    compatible = parent["scope"] == child["scope"]
    p, c = index(parent["rows"]), index(child["rows"])
    reference = [
        row["score"]
        for row in p.values()
        if row["score"] is not None and row.get("feasible") is True
    ]
    rows = pair(p, c, direction, standardizer(reference)) if compatible else []
    for row in rows:
        row["features"] = features(row["parent"].get("features", {}), expected)
    return {
        "compatible": compatible,
        "pairs": rows,
        "structure": summarize(rows),
        "parent_unpaired": sorted(
            p.keys() - c.keys() if compatible else p.keys(), key=str
        ),
        "child_unpaired": sorted(
            c.keys() - p.keys() if compatible else c.keys(), key=str
        ),
        "uncertainty": describe(
            row["delta"] for row in rows if row["delta"] is not None
        ),
    }
