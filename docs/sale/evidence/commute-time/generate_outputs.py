from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


SCENARIOS = [
    "destination/selected",
    "max-travel-time/any",
    "max-travel-time/15-min",
    "max-travel-time/30-min",
    "max-travel-time/45-min",
    "max-travel-time/60-min",
    "time-of-day/now",
    "time-of-day/off-peak",
    "time-of-day/rush-hour",
    "travel-mode/bike",
    "travel-mode/drive",
    "travel-mode/transit",
    "travel-mode/walk",
]


def read_source_url(scenario: str) -> str:
    path = ROOT / scenario / "source_url.txt"

    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {path}")

    return url


def write_json(path, data, overwrite=False):
    if path.exists() and not overwrite:
        print(f"SKIPPED (already exists): {path}")
        return

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print(f"CREATED: {path}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate adapter outputs for commute-time fixtures."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing existing actual_output.json files.",
    )
    args = parser.parse_args()

    created = 0

    for scenario in SCENARIOS:
        source_url = read_source_url(scenario)

        actual_state = extract_search_query_state(source_url)

        if not isinstance(actual_state, dict):
            raise TypeError(
                f"{scenario}: adapter did not return a dictionary."
            )

        output_path = (
            ROOT / scenario / "fixture" / "actual_output.json"
        )

        write_json(output_path, actual_state, args.overwrite)

        print(f"CREATED: {scenario}/fixture/actual_output.json")
        created += 1

    print(f"\nCompleted: {created} actual outputs.")


if __name__ == "__main__":
    main()