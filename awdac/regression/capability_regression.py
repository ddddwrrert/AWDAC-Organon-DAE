def missing(before, after):
    if before["error"] or after["error"]:
        return []
    return sorted(
        {item["name"] for item in before["components"]}
        - {item["name"] for item in after["components"]}
    )
