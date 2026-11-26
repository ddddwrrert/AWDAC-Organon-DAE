def status(component, observations, controls):
    key = (component["name"], component["line"])
    if key in controls:
        return "validated"
    if key in observations:
        return "observed"
    return "hypothesized" if component["loops"] or component["calls"] else "unknown"
