from typing import Protocol
from pathlib import Path
import hashlib
import json


class Observer(Protocol):
    def contexts(self, task, parent, population): ...
    def evaluated(self, **event): ...


class Backend(Protocol):
    def run(self, observer: Observer | None): ...


def run(backend: Backend, observer: Observer | None):
    return backend.run(observer)


def manifest(root):
    root = Path(root)
    return {
        file.relative_to(root)
        .as_posix(): hashlib.file_digest(stream, "sha256")
        .hexdigest()
        for file in sorted(root.rglob("*"))
        if file.is_file() and ".git" not in file.relative_to(root).parts
        for stream in [_digest_stream(file)]
    }


def _digest_stream(file):
    from io import BytesIO

    return BytesIO(file.read_bytes())


def load_config(root):
    return {
        name: json.loads((root / f"{name}.yaml").read_text(encoding="utf-8"))
        for name in ("awdac", "evidence", "budget")
    }


def inspect_run(root):
    import re
    from ..budget.budget_tracker import snapshot
    from .population_adapter import observe

    root = Path(root)
    cap = json.loads((root / "budget.json").read_text(encoding="utf-8"))["max"]
    candidates = sorted(
        path.name
        for path in (root / "candidates").iterdir()
        if path.is_dir() and re.fullmatch(r"c[0-9]{6}", path.name)
    )
    lines = (root / "population.jsonl").read_text(encoding="utf-8").splitlines()
    evaluations = {}
    for candidate in candidates:
        path = root / "evals" / f"{candidate}.json"
        if path.is_file():
            evaluations[candidate] = json.loads(path.read_text(encoding="utf-8"))
    return {
        "budget": snapshot(
            sum(candidate != "c000000" for candidate in candidates),
            cap,
            "candidate_attempt",
        ),
        "population": observe(json.loads(line) for line in lines if line.strip()),
        "evaluations": evaluations,
    }


def native_snapshot(root):
    import re
    from ..budget.budget_tracker import snapshot

    cap = json.loads((root / "budget.json").read_text(encoding="utf-8"))["max"]
    candidates = root / "candidates"
    used = sum(
        path.is_dir()
        and path.name != "c000000"
        and re.fullmatch(r"c[0-9]{6}", path.name) is not None
        for path in candidates.iterdir()
    )
    return snapshot(used, cap, "candidate_attempt")


def native_population(root):
    path = root / "population.jsonl"
    return (
        [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if path.is_file()
        else []
    )


def native_candidate(task, root, candidate, scope, *, fitness=None):
    import re
    from .evaluation_adapter import native_evidence

    if not re.fullmatch(r"c[0-9]{6}", candidate):
        raise ValueError("invalid native candidate ID")
    settings = json.loads((task / "task.json").read_text(encoding="utf-8"))
    candidate_dir = (root / "candidates" / candidate).resolve()
    program = (candidate_dir / settings["program"]).resolve()
    if not program.is_relative_to(candidate_dir):
        raise ValueError("candidate program outside its directory")
    path = root / "evals" / f"{candidate}.json"
    raw = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    if fitness is not None:
        raw["fitness"] = fitness
    return {
        "id": candidate,
        "source": program.read_text(encoding="utf-8", errors="replace"),
        "evaluation": native_evidence(raw, scope),
    }
