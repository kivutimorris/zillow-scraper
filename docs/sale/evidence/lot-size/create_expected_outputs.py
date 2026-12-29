"""Create expected outputs for Sale Lot Size evidence.

Expected outputs are derived from the captured source URLs and independently
validated against the documented scenario values.

Run:
    python create_expected_outputs.py

Replace existing expected files only with:
    python create_expected_outputs.py --overwrite
"""

import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parent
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


def read_source_state(source: Path):
    url = source.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {source}")

    parts = urlsplit(url)

    if (
        parts.scheme != "https"
        or parts.netloc.lower()
        not in {"www.zillow.com", "zillow.com"}
    ):
        raise ValueError(f"Invalid Zillow URL: {url!r}")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route {parts.path!r}: {source}"
        )

    query = parse_qs(parts.query, keep_blank_values=True)
    states = query.get("searchQueryState", [])

    if len(states) != 1:
        raise ValueError(
            f"Expected exactly one searchQueryState: {source}"
        )

    state = json.loads(states[0])

    if not isinstance(state, dict):
        raise ValueError(
            f"searchQueryState must be an object: {source}"
        )

    return parts.path, state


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
        help="Replace existing expected output files.",
    )
    args = parser.parse_args()

    failures = 0

    for name, expected_lot in SCENARIOS.items():
        source = ROOT / name / "source_url.txt"
        target = ROOT / name / "expected_output.json"

        if not source.is_file():
            print(f"ERROR {name}: source_url.txt missing")
            failures += 1
            continue

        try:
            route, state = read_source_state(source)

            validate_lot_state(state, expected_lot)

            output = {
                "route": route,
                "search_query_state": state,
            }

            result = write_json(
                target,
                output,
                args.overwrite,
            )

            print(f"{result}: {name}/expected_output.json")

        except Exception as exc:
            print(f"ERROR {name}: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
