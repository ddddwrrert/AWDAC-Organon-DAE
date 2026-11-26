from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    fact: str
    evidence_id: str
