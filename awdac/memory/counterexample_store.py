def entry(diagnosis, packet):
    if diagnosis["primary"] not in (None, "unknown"):
        return ("counterexample", {"diagnosis": diagnosis, "pairs": packet["pairs"]})
