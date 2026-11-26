def pair(parent, child, direction, normalize):
    records = []
    for seed in parent.keys() & child.keys():
        before, after = parent[seed], child[seed]
        p, c = before["score"], after["score"]
        valid = (
            p is not None
            and c is not None
            and before.get("feasible") is True
            and after.get("feasible") is True
        )
        delta = direction * (c - p) if valid else None
        records.append(
            {
                "seed": seed,
                "parent": before,
                "child": after,
                "delta": delta,
                "relative": delta / abs(p) if valid and p else None,
                "parent_z": normalize(p) if valid else None,
                "child_z": normalize(c) if valid else None,
            }
        )
    return sorted(records, key=lambda row: str(row["seed"]))
