import argparse
import json
from pathlib import Path


def compare(left, right):
    return [
        {
            "backend": run["backend"],
            "budget_used": run["budget_used"],
            "paired_means": [
                report["seed_evidence"]["uncertainty"]["mean"]
                for report in run["reports"]
            ],
        }
        for run in (left, right)
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("reports", nargs=2, type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            compare(
                *(json.loads(path.read_text(encoding="utf-8")) for path in args.reports)
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
