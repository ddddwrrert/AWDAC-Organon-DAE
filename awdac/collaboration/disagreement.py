from dataclasses import asdict


def record(proposal, rebuttal):
    if proposal is not None and rebuttal is not None:
        return {"proposal": asdict(proposal), "rebuttal": asdict(rebuttal)}
    return None
