from .algorithm_extractor import extract
from .evidence_validator import status
from .source_analyzer import analyze


def profile(source, observations=(), controls=()):
    tree, error = analyze(source)
    return {
        "error": error,
        "components": [
            {**component, "status": status(component, observations, controls)}
            for component in extract(tree)
        ],
    }
