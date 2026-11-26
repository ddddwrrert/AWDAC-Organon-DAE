def observe(rows):
    return tuple({"id": row["id"], "fitness": row.get("fitness")} for row in rows)
