import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DESTINATION = {
    "value": "35 Mm Pictures, Lear Rd, Avon Lake, OH",
}

COORDINATES = {
    "commuteLat": 41.505985,
    "commuteLng": -81.98806,
}

SCENARIOS = {
    "destination/selected": {
        "comDest": DESTINATION,
    },
    "max-travel-time/any": {
        "comDest": DESTINATION,
    },
    "max-travel-time/15-min": {
        "comDest": DESTINATION,
        "comMax": {"value": 15},
    },
    "max-travel-time/30-min": {
        "comDest": DESTINATION,
        "comMax": {"value": 30},
    },
    "max-travel-time/45-min": {
        "comDest": DESTINATION,
        "comMax": {"value": 45},
    },
    "max-travel-time/60-min": {
        "comDest": DESTINATION,
        "comMax": {"value": 60},
    },
    "time-of-day/now": {
        "comDest": DESTINATION,
    },
    "time-of-day/off-peak": {
        "comDest": DESTINATION,
        "comTime": {"value": "offPeak"},
    },
    "time-of-day/rush-hour": {
        "comDest": DESTINATION,
        "comTime": {"value": "rushHour"},
    },
    "travel-mode/drive": {
        "comDest": DESTINATION,
        "comTime": {"value": "rushHour"},
    },
    "travel-mode/transit": {
        "comDest": DESTINATION,
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "transit"},
    },
    "travel-mode/walk": {
        "comDest": DESTINATION,
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "walking"},
    },
    "travel-mode/bike": {
        "comDest": DESTINATION,
        "comTime": {"value": "rushHour"},
        "comMode": {"value": "biking"},
    },
}

def write_atomically(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            temporary_path = Path(handle.name)

        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()

def main() -> int:
    created = skipped = 0

    for scenario, filter_state in SCENARIOS.items():
        scenario_dir = ROOT / Path(scenario)
        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"

        if not source_path.is_file():
            print(f"FAILED: Missing source: {scenario}")
            return 1

        if expected_path.exists() and expected_path.stat().st_size > 0:
            print(f"SKIPPED (existing expected): {scenario}")
            skipped += 1
            continue

        output = {
            "route": "/homes/for_rent/",
            "filter_state": filter_state,
            "top_level": COORDINATES,
        }

        write_atomically(expected_path, output)
        print(f"CREATED: {scenario}/expected_output.json")
        created += 1

    print()
    print(f"Expected fixtures created: {created}")
    print(f"Existing fixtures skipped: {skipped}")
    print(f"Scenario definitions:      {len(SCENARIOS)}")

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
