import json
from tempfile import TemporaryDirectory
from pathlib import Path
from .run_awdac import demo


def main():
    with TemporaryDirectory() as temp:
        variants = {
            "full": {},
            "without_acu": {"acu": False},
            "without_hdpe": {"hdpe": False},
        }
        results = {
            name: demo(Path(temp) / name, switches)
            for name, switches in variants.items()
        }
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
