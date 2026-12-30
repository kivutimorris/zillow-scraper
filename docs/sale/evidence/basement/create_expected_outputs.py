"""Create expected outputs for Sale Basement filter evidence."""

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "unchecked": {},
    "checked/finished": {
        "hbas": {"value": True},
        "basf": {"value": True},
    },
    "checked/unfinished": {
        "hbas": {"value": True},
        "basu": {"value": True},
    },
    "checked/checked-and-unchecked": {
        "hbas": {"value": True},
        "basf": {"value": True},
        "basu": {"value": True},
    },
}


def read_source_state(folder):
    source = ROOT / folder / "source_url.txt"

    if not source.is_file():
        raise FileNotFoundError(f"Missing source URL: {source}")

    url = source.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {source}")

    parts = urlsplit(url)

    if (
        parts.scheme != "https"
        or parts.hostname is None
        or not (
            parts.hostname == "zillow.com"
            or parts.hostname.endswith(".zillow.com")
        )
    ):
        raise ValueError(f"{folder}: Invalid Zillow URL.")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{folder}: Expected route {EXPECTED_ROUTE}, "
            f"got {parts.path!r}."
        )

    query = parse_qs(parts.query, keep_blank_values=True)
    values = query.get("searchQueryState", [])

    if len(values) != 1:
        raise ValueError(
            f"{folder}: Expected exactly one searchQueryState."
        )

    try:
        state = json.loads(values[0])
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{folder}: Invalid searchQueryState JSON: {exc}"
        ) from exc

    if not isinstance(state, dict):
        raise ValueError(
            f"{folder}: searchQueryState must be an object."
        )

    return parts.path, state


def validate_basement_state(state, expected, folder):
    filters = state.get("filterState")

    if not isinstance(filters, dict):
        raise ValueError(
            f"{folder}: filterState must be an object."
        )

    keys = ("hbas", "basf", "basu")

    for key in keys:
        actual_present = key in filters
        expected_present = key in expected

        if actual_present != expected_present:
            raise ValueError(
                f"{folder}: {key} presence mismatch. "
                f"Expected {expected.get(key, '<omitted>')!r}, "
                f"got {filters.get(key, '<omitted>')!r}."
            )

        if expected_present and filters[key] != expected[key]:
            raise ValueError(
                f"{folder}: Expected {key}={expected[key]!r}, "
                f"got {filters[key]!r}."
            )


def write_json(path, data, overwrite=False):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")

    try:
        temporary.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()

    return "CREATED"


def main():
    parser = argparse.ArgumentParser(
        description="Create expected Sale Basement outputs."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing expected output files.",
    )
    args = parser.parse_args()

    failures = 0

    for folder, expected in SCENARIOS.items():
        try:
            route, state = read_source_state(folder)
            validate_basement_state(state, expected, folder)

            output = {
                "route": route,
                "search_query_state": state,
            }

            result = write_json(
                ROOT / folder / "expected_output.json",
                output,
                args.overwrite,
            )

            print(f"{result}: {folder}/expected_output.json")

        except Exception as exc:
            failures += 1
            print(f"ERROR {folder}: {exc}")

    print(f"\nScenarios: {len(SCENARIOS)}")
    print(f"Errors: {failures}")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())