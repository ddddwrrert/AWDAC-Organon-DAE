from dataclasses import dataclass


@dataclass(frozen=True)
class AlgorithmDesign:
    mechanism: str
    changed_components: tuple[str, ...]
