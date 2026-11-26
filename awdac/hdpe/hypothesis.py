from dataclasses import dataclass
from .observation import Observation


@dataclass(frozen=True)
class Hypothesis:
    observation: Observation
    prediction: str
    expected_min_delta: float = 0.0
