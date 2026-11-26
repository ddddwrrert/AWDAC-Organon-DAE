def snapshot(used, limit, unit):
    if (
        type(used) is not int
        or type(limit) is not int
        or not 0 <= used <= limit
        or not unit
    ):
        raise ValueError("invalid native budget snapshot")
    return {"used": used, "limit": limit, "unit": unit, "remaining": limit - used}
