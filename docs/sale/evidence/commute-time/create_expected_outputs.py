from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse


ROOT = Path(__file__).resolve().parent

DESTINATION = "35 Brix, Massillon Rd, Uniontown, OH"

SCENARIOS = {
    "destination/selected": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": None,
        "comTime": None,
    },
    "max-travel-time/any": {
        "comDest": DESTINATION,
        "comMax": None,
        "comMode": "walking",
        "comTime": None,
    },
    "max-travel-time/15-min": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": "walking",
        "comTime": None,
    },
    "max-travel-time/30-min": {
        "comDest": DESTINATION,
        "comMax": 30,
        "comMode": "walking",
        "comTime": None,
    },
    "max-travel-time/45-min": {
        "comDest": DESTINATION,
        "comMax": 45,
        "comMode": "walking",
        "comTime": None,
    },
    "max-travel-time/60-min": {
        "comDest": DESTINATION,
        "comMax": 60,
        "comMode": "walking",
        "comTime": None,
    },
    "time-of-day/now": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": "walking",
        "comTime": None,
    },
    "time-of-day/off-peak": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": "walking",
        "comTime": "offPeak",
    },
    "time-of-day/rush-hour": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": "walking",
        "comTime": "rushHour",
    },
    "travel-mode/bike": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": "biking",
        "comTime": None,
    },
    "travel-mode/drive": {
    "comDest": DESTINATION,
    "comMax": None,
    "comMode": None,
    "comTime": None,
    },
    "travel-mode/transit": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": "transit",
        "comTime": None,
    },
    "travel-mode/walk": {
        "comDest": DESTINATION,
        "comMax": 15,
        "comMode": "walking",
        "comTime": None,
    },
}


def read_source_url(scenario: str) -> str:
    path = ROOT / scenario / "source_url.txt"

    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {path}")

    return url


def extract_source_state(url: str) -> dict:
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Source URL must use HTTP or HTTPS.")

    if parsed.netloc.lower() not in {"www.zillow.com", "zillow.com"}:
        raise ValueError(f"Unexpected host: {parsed.netloc}")

    if parsed.path.rstrip("/") != "/homes/for_sale":
        raise ValueError(f"Unexpected Zillow route: {parsed.path}")

    params = parse_qs(parsed.query, keep_blank_values=True)
    values = params.get("searchQueryState", [])

    if len(values) != 1:
        raise ValueError(
            "Source URL must contain exactly one searchQueryState parameter."
        )

    state = json.loads(values[0])

    if not isinstance(state, dict):
        raise ValueError("searchQueryState must decode to a JSON object.")

    return state


def get_commute_value(filter_state: dict, key: str):
    entry = filter_state.get(key)

    if entry is None:
        return None

    if not isinstance(entry, dict) or "value" not in entry:
        raise ValueError(f"{key} must contain a value object.")

    return entry["value"]


def validate_commute_state(state: dict, expected: dict, scenario: str):
    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError(f"{scenario}: filterState is missing or invalid.")

    for key, expected_value in expected.items():
        actual_value = get_commute_value(filter_state, key)

        if actual_value != expected_value:
            raise ValueError(
                f"{scenario}: {key} expected {expected_value!r}, "
                f"got {actual_value!r}"
            )

        if expected_value is None and key in filter_state:
            raise ValueError(
                f"{scenario}: {key} should be omitted, not explicitly set."
            )

    for key in ("commuteLat", "commuteLng"):
        if key not in state:
            raise ValueError(f"{scenario}: missing top-level {key}.")

        if not isinstance(state[key], (int, float)):
            raise ValueError(f"{scenario}: {key} must be numeric.")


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
        description="Create expected commute-time JSON outputs."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing existing expected_output.json files.",
    )
    args = parser.parse_args()

    created = 0

    for scenario, expected in SCENARIOS.items():
        source_url = read_source_url(scenario)
        state = extract_source_state(source_url)
        validate_commute_state(state, expected, scenario)

        output_path = ROOT / scenario / "expected_output.json"
        write_json(output_path, state, args.overwrite)

        print(f"CREATED: {scenario}/expected_output.json")
        created += 1

    print(f"\nCompleted: {created} expected outputs.")


if __name__ == "__main__":
    main()