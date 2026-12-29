"""Generate actual outputs for Sale Lot Size evidence.

Actual search states are extracted through:
    filter.functions.url_state_adapter.extract_search_query_state

Run:
    python generate_outputs.py

Replace existing actual files only with:
    python generate_outputs.py --overwrite
"""

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[3]

sys.path.insert(0, str(REPOSITORY_ROOT))

from filter.functions.url_state_adapter import (
    extract_search_query_state,
)


EXPECTED_ROUTE = "/homes/for_sale/"

VALUES = (
    1000,
    2000,
    3000,
    4000,
    5000,
    7500,
    10890,
    21780,
    43560,
    87120,
    217800,
    435600,
    871200,
    2178000,
    4356000,
)

SCENARIOS = {
    **{
        f"min-only/{value}": {"min": value}
        for value in VALUES
    },
    "min-only/no-min": None,

    **{
        f"max-only/{value}": {"max": value}
        for value in VALUES
    },
    "max-only/no-max": None,

    "min-and-max/1000-to-4356000": {
        "min": 1000,
        "max": 4356000,
    },
    "min-and-max/10890-to-21780": {
        "min": 10890,
        "max": 21780,
    },
    "min-and-max/5000-to-43560": {
        "min": 5000,
        "max": 43560,
    },
    "min-and-max/5000-to-4356000": {
        "min": 5000,
        "max": 4356000,
    },
}


def validate_lot_state(state, expected):
    filters = state.get("filterState")

    if not isinstance(filters, dict):
        raise ValueError("filterState must be an object")

    if expected is None:
        if "lot" in filters:
            raise ValueError(
                f"Expected lot key omitted, got {filters['lot']!r}"
            )
        return

    actual = filters.get("lot")

    if actual != expected:
        raise ValueError(
            f"Expected lot={expected!r}, got {actual!r}"
        )


def write_json(path: Path, data, overwrite: bool):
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
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual output files.",
    )
    args = parser.parse_args()

    failures = 0

    for name, expected_lot in SCENARIOS.items():
        source = ROOT / name / "source_url.txt"

        target = (
            ROOT
            / name
            / "fixture"
            / "actual_output.json"
        )

        if not source.is_file():
            print(f"ERROR {name}: source_url.txt missing")
            failures += 1
            continue

        try:
            url = source.read_text(encoding="utf-8").strip()

            if not url:
                raise ValueError("source_url.txt is empty")

            parts = urlsplit(url)

            if (
                parts.scheme != "https"
                or parts.netloc.lower()
                not in {"www.zillow.com", "zillow.com"}
            ):
                raise ValueError(f"Invalid Zillow URL: {url!r}")

            if parts.path != EXPECTED_ROUTE:
                raise ValueError(
                    f"Unexpected route {parts.path!r}"
                )

            # Actual state must come from the shared adapter.
            state = extract_search_query_state(url)

            validate_lot_state(state, expected_lot)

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
                f"{name}/fixture/actual_output.json"
            )

        except Exception as exc:
            print(f"ERROR {name}: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
