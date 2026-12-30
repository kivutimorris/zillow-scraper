"""Generate actual outputs for Sale Basement filter evidence.

Actual search states are extracted through the shared URL-state adapter.
"""

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[3]
EXPECTED_ROUTE = "/homes/for_sale/"

sys.path.insert(0, str(REPOSITORY_ROOT))

from filter.functions.url_state_adapter import (
    extract_search_query_state,
)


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


def validate_basement_state(state, expected, folder):
    if not isinstance(state, dict):
        raise ValueError("Adapter did not return a JSON object.")

    filters = state.get("filterState")

    if not isinstance(filters, dict):
        raise ValueError("filterState must be an object.")

    for key in ("hbas", "basf", "basu"):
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
        description="Generate actual Sale Basement outputs."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual output files.",
    )
    args = parser.parse_args()

    failures = 0

    for folder, expected in SCENARIOS.items():
        source = ROOT / folder / "source_url.txt"
        target = (
            ROOT / folder / "fixture" / "actual_output.json"
        )

        try:
            if not source.is_file():
                raise FileNotFoundError(
                    f"Missing source URL: {source}"
                )

            url = source.read_text(encoding="utf-8").strip()

            if not url:
                raise ValueError("Source URL is empty.")

            parts = urlsplit(url)

            if (
                parts.scheme != "https"
                or parts.hostname is None
                or not (
                    parts.hostname == "zillow.com"
                    or parts.hostname.endswith(".zillow.com")
                )
            ):
                raise ValueError("Invalid Zillow URL.")

            if parts.path != EXPECTED_ROUTE:
                raise ValueError(
                    f"Expected route {EXPECTED_ROUTE}, "
                    f"got {parts.path!r}."
                )

            # Actual state must come from the shared adapter.
            state = extract_search_query_state(url)

            validate_basement_state(state, expected, folder)

            output = {
                "route": parts.path,
                "search_query_state": state,
            }

            result = write_json(
                target,
                output,
                args.overwrite,
            )

            print(
                f"{result}: "
                f"{folder}/fixture/actual_output.json"
            )

        except Exception as exc:
            failures += 1
            print(f"ERROR {folder}: {exc}")

    print(f"\nScenarios: {len(SCENARIOS)}")
    print(f"Errors: {failures}")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())