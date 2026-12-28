import argparse
import json
import os
import tempfile
from pathlib import Path

from conftest import (
    EVIDENCE_ID,
    EXPECTED_ROUTE,
    EVIDENCE_ROOT,
    SCENARIOS,
)


def write_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2, sort_keys=True)
            file.write("\n")

        os.replace(temp_name, path)

    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def build_expected_output(scenario_name: str) -> dict:
    return {
        "evidence_id": EVIDENCE_ID,
        "scenario": scenario_name,
        "route": EXPECTED_ROUTE,
        "popular_amenities": SCENARIOS[scenario_name],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Generate independent expected outputs for "
            "Popular Amenities URL-state evidence."
        )
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing expected_output.json files.",
    )
    args = parser.parse_args()

    generated = 0
    skipped = 0

    for scenario_name in sorted(SCENARIOS):
        output_path = (
            EVIDENCE_ROOT
            / scenario_name
            / "expected_output.json"
        )

        if output_path.exists() and not args.overwrite:
            print(f"SKIP existing: {scenario_name}")
            skipped += 1
            continue

        expected = build_expected_output(scenario_name)
        write_json_atomic(output_path, expected)

        print(f"GENERATED: {scenario_name}")
        generated += 1

    print()
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Total:     {len(SCENARIOS)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
