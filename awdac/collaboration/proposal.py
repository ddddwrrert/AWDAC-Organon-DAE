from dataclasses import dataclass


@dataclass(frozen=True)
class Proposal:
    direction: str
    rationale: str
