def check(packet, tolerance):
    mean = packet["uncertainty"]["mean"]
    return mean is not None and mean < -tolerance
