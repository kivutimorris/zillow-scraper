import json
import os
import tempfile
from pathlib import Path

SCENARIOS = {
    "any": {},
    "1-plus": {"baths": {"min": 1}},
    "1.5-plus": {"baths": {"min": 1.5}},
    "2-plus": {"baths": {"min": 2}},
    "3-plus": {"baths": {"min": 3}},
    "4-plus": {"baths": {"min": 4}},
}

EXPECTED_ROUTE = "/homes/recently_sold/"

def write_json_safely(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and path.stat().st_size > 0:
        print(f"SKIPPED (existing output): {path.parent.name}")
        return

    fd, temp_name = tempfile.mkstemp(
        prefix="expected_",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=4)
            file.write("\n")

        os.replace(temp_name, path)
        print(f"CREATED: {path.parent.name}")
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)

def main() -> None:
    root = Path(__file__).resolve().parent

    for scenario, filter_state in SCENARIOS.items():
        scenario_dir = root / scenario

        if not (scenario_dir / "source_url.txt").is_file():
            print(f"MISSING SOURCE URL: {scenario}")
            continue

        expected = {
            "route": EXPECTED_ROUTE,
            "filter_state": filter_state,
        }

        write_json_safely(
            scenario_dir / "expected_output.json",
            expected,
        )

if __name__ == "__main__":
    main()
