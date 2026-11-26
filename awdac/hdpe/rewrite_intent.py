from dataclasses import dataclass
from typing import Literal
from .algorithm_design import AlgorithmDesign
from .hypothesis import Hypothesis


@dataclass(frozen=True)
class RewriteIntent:
    mode: Literal["local", "refactor", "radical"]
    design: AlgorithmDesign
    hypothesis: Hypothesis | None = None
