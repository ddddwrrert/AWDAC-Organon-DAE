from dataclasses import dataclass


@dataclass(frozen=True)
class Rebuttal:
    reason: str
    alternative: str
