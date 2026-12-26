import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUTE = "/homes/for_rent/"

SCENARIOS = {
    "any": None,
    "1-day": "1",
    "7-days": "7",
    "14-days": "14",
    "30-days": "30",
    "90-days": "90",
    "6-months": "6m",
    "12-months": "12m",
    "24-months": "24m",
    "36-months": "36m",
}


def atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> None:
    created = 0
    skipped = 0

    for scenario, value in SCENARIOS.items():
        output_path = ROOT / scenario / "expected_output.json"

        if output_path.exists() and output_path.stat().st_size > 0:
            print(f"SKIP existing: {scenario}")
            skipped += 1
            continue

        filter_state = {}

        if value is not None:
            filter_state["doz"] = {"value": value}

        expected = {
            "route": ROUTE,
            "filter_state": filter_state,
        }

        atomic_write(output_path, expected)
        print(f"CREATED: {scenario}")
        created += 1

    print()
    print(f"Created: {created}")
    print(f"Skipped: {skipped}")
    print(f"Total scenarios: {len(SCENARIOS)}")


if __name__ == "__main__":
    main()
