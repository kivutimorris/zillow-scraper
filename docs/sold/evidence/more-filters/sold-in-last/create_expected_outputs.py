from pathlib import Path
import json
import os
import tempfile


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

ROUTE = "/homes/recently_sold/"


def build_expected(value):
    filter_state = {}

    if value is not None:
        filter_state["doz"] = {"value": value}

    return {
        "route": ROUTE,
        "filter_state": filter_state,
    }


def write_json_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2)
            file.write("\n")

        os.replace(temp_name, path)

    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def main():
    created = 0
    skipped = 0

    for scenario, value in SCENARIOS.items():
        folder = Path(scenario)
        source = folder / "source_url.txt"
        output = folder / "expected_output.json"

        if not source.is_file():
            raise FileNotFoundError(f"Missing source capture: {source}")

        if output.exists() and output.stat().st_size > 0:
            print(f"SKIPPED existing output: {output}")
            skipped += 1
            continue

        expected = build_expected(value)
        write_json_atomic(output, expected)

        print(f"CREATED: {output}")
        created += 1

    print(f"\nSummary: {created} created, {skipped} skipped.")


if __name__ == "__main__":
    main()
