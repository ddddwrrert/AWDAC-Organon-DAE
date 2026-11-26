import argparse
import json
from pathlib import Path
from os import replace
from tempfile import NamedTemporaryFile

from .run_awdac import ROOT, demo

PROFILES = ("baseline", "acu", "hdpe", "awdac")


def configuration(profile):
    path = ROOT / "experiments" / profile / "config.json"
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        dir=path.parent, delete=False, mode="w", encoding="utf-8"
    ) as out:
        temporary = Path(out.name)
        try:
            json.dump(payload, out, indent=2, allow_nan=False)
            out.write("\n")
        except BaseException:
            out.close()
            temporary.unlink()
            raise
    try:
        replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def run_profile(profile, runtime):
    settings = configuration(profile)
    result = demo(runtime / "memory" / profile, settings)
    reports = result["reports"]
    for directory, field in (
        ("evidence", "seed_evidence"),
        ("capabilities", "capabilities"),
    ):
        write_json(
            runtime / directory / f"{profile}.json",
            [{"id": report["id"], field: report[field]} for report in reports],
        )
    write_json(runtime / "reports" / f"{profile}.json", result)
    write_json(
        runtime / "logs" / f"{profile}.json",
        {
            "profile": profile,
            "budget_used": result["budget_used"],
            "reports": len(reports),
            "settings": settings,
        },
    )
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Run a mock experiment profile or the full ablation"
    )
    parser.add_argument(
        "--profile", choices=(*PROFILES, "ablation"), default="ablation"
    )
    parser.add_argument("--runtime", type=Path, default=ROOT / "runtime")
    args = parser.parse_args()
    if args.profile == "ablation":
        names = configuration("ablation")["profiles"]
        if tuple(names) != PROFILES:
            raise ValueError("ablation must list the four supported profiles in order")
        results = {name: run_profile(name, args.runtime) for name in names}
        write_json(args.runtime / "reports" / "ablation.json", results)
    else:
        results = {args.profile: run_profile(args.profile, args.runtime)}
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
