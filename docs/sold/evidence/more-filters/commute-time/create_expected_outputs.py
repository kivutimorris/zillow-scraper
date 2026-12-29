import argparse
import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DESTINATION = "35 Dollar Massage, E Ridge Rd, Rochester, NY"
LAT = 43.20234
LNG = -77.5671
ROUTE = "/homes/recently_sold/"

BASE_FILTER = {
    "comDest": {"value": DESTINATION},
}

BASE_TOP_LEVEL = {
    "commuteLat": LAT,
    "commuteLng": LNG,
}

SCENARIOS = {
    "destination/selected": {
        "comMax": {"value": 15},
    },
    "max-travel-time/any": {},
    "max-travel-time/15-min": {
        "comMax": {"value": 15},
    },
    "max-travel-time/30-min": {
        "comMax": {"value": 30},
    },
    "max-travel-time/45-min": {
        "comMax": {"value": 45},
    },
    "max-travel-time/60-min": {
        "comMax": {"value": 60},
    },
    "time-of-day/now": {},
    "time-of-day/off-peak": {
        "comTime": {"value": "offPeak"},
    },
    "time-of-day/rush-hour": {
        "comTime": {"value": "rushHour"},
    },
    "travel-mode/bike": {
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "biking"},
    },
    "travel-mode/drive": {
        "comTime": {"value": "rushHour"},
    },
    "travel-mode/transit": {
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "transit"},
    },
    "travel-mode/walk": {
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "walking"},
    },
}


def atomic_write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing populated expected_output.json files.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    created = 0
    overwritten = 0
    skipped = 0

    for scenario, observed_filter in SCENARIOS.items():
        path = ROOT / scenario / "expected_output.json"
        existed_populated = path.exists() and path.stat().st_size > 0

        if existed_populated and not args.overwrite:
            print(f"SKIPPED (existing populated): {scenario}")
            skipped += 1
            continue

        expected = {
            "route": ROUTE,
            "filter_state": {
                **BASE_FILTER,
                **observed_filter,
            },
            "top_level": BASE_TOP_LEVEL,
        }

        atomic_write_json(path, expected)
        if existed_populated:
            print(f"OVERWRITTEN: {scenario}/expected_output.json")
            overwritten += 1
        else:
            print(f"CREATED: {scenario}/expected_output.json")
            created += 1

    print()
    print(f"Created: {created}")
    print(f"Overwritten: {overwritten}")
    print(f"Skipped: {skipped}")
    print(f"Total scenarios: {len(SCENARIOS)}")


if __name__ == "__main__":
    main()