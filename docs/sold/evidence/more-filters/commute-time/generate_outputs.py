import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[4]

sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


SCENARIOS = (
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
)

EXPECTED_ROUTE = "/homes/recently_sold/"

COMMUTE_FILTER_KEYS = (
    "comDest",
    "comMax",
    "comTime",
    "comMode",
)

COMMUTE_TOP_LEVEL_KEYS = (
    "commuteLat",
    "commuteLng",
)


def read_source_url(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"Expected HTTPS URL: {path}")

    if parsed.hostname not in ("zillow.com", "www.zillow.com"):
        raise ValueError(f"Unexpected URL host '{parsed.hostname}': {path}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route '{parsed.path}' in {path}; "
            f"expected '{EXPECTED_ROUTE}'"
        )

    return url


def extract_output(url: str) -> dict:
    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise TypeError("Adapter did not return a dictionary.")

    filter_state = state.get("filterState", {})
    if not isinstance(filter_state, dict):
        raise TypeError("searchQueryState.filterState is not a dictionary.")

    output_filter = {
        key: filter_state[key]
        for key in COMMUTE_FILTER_KEYS
        if key in filter_state
    }

    output_top_level = {
        key: state[key]
        for key in COMMUTE_TOP_LEVEL_KEYS
        if key in state
    }

    return {
        "route": EXPECTED_ROUTE,
        "filter_state": output_filter,
        "top_level": output_top_level,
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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Sold Commute Time actual-output fixtures."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual_output.json files.",
    )
    args = parser.parse_args()

    created = 0
    skipped = 0
    failed = 0

    for scenario in SCENARIOS:
        scenario_dir = ROOT / scenario
        source_path = scenario_dir / "source_url.txt"
        output_path = scenario_dir / "fixture" / "actual_output.json"

        if (
            output_path.exists()
            and output_path.stat().st_size > 0
            and not args.overwrite
        ):
            print(f"SKIPPED (existing populated): {scenario}")
            skipped += 1
            continue

        try:
            url = read_source_url(source_path)
            actual = extract_output(url)
            atomic_write_json(output_path, actual)

            print(f"CREATED: {scenario}/fixture/actual_output.json")
            created += 1

        except Exception as exc:
            print(f"FAILED: {scenario}: {exc}")
            failed += 1

    print()
    print(f"Created: {created}")
    print(f"Skipped: {skipped}")
    print(f"Failed:  {failed}")
    print(f"Total scenarios: {len(SCENARIOS)}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())