import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

EXPECTED_ROUTE = "/homes/recently_sold/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

EXPECTED_BEDS = {
    "any": None,
    "1-plus": 1,
    "2-plus": 2,
    "3-plus": 3,
    "4-plus": 4,
    "5-plus": 5,
}


def extract_beds_output(url: str, scenario: str) -> dict:
    parts = urlsplit(url)

    if parts.scheme != "https":
        raise ValueError("URL must use HTTPS")

    if parts.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected host: {parts.hostname}")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(f"Unexpected route: {parts.path}")

    query_items = parse_qsl(parts.query, keep_blank_values=True)
    state_values = [
        value for key, value in query_items
        if key == "searchQueryState"
    ]

    if len(state_values) != 1:
        raise ValueError("Expected exactly one searchQueryState")

    state = extract_search_query_state(url)
    filter_state = state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object")

    if scenario == "any":
        if "beds" in filter_state:
            raise ValueError("'any' scenario unexpectedly contains beds")
        scoped_state = {}
    else:
        if "beds" not in filter_state:
            raise ValueError("Expected beds key is missing")

        beds = filter_state["beds"]
        if not isinstance(beds, dict) or set(beds) != {"min"}:
            raise ValueError("beds must contain only the min key")

        actual_min = beds["min"]
        expected_min = EXPECTED_BEDS[scenario]

        if type(actual_min) is not type(expected_min):
            raise ValueError(
                f"Wrong JSON type for min: expected "
                f"{type(expected_min).__name__}, got "
                f"{type(actual_min).__name__}"
            )

        if actual_min != expected_min:
            raise ValueError(
                f"Wrong minimum: expected {expected_min}, got {actual_min}"
            )

        scoped_state = {"beds": {"min": actual_min}}

    return {
        "route": parts.path,
        "filter_state": scoped_state,
    }


def write_json_safely(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and path.stat().st_size > 0:
        print(f"SKIPPED (existing output): {path.parent.name}")
        return

    fd, temp_name = tempfile.mkstemp(
        prefix="actual_",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=4)
            file.write("\n")

        os.replace(temp_name, path)
        print(f"GENERATED: {path.parent.name}")
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def main() -> None:
    root = Path(__file__).resolve().parent
    generated = 0
    skipped = 0
    failed = []

    for scenario in EXPECTED_BEDS:
        scenario_dir = root / scenario
        source_file = scenario_dir / "source_url.txt"
        output_file = scenario_dir / "fixture" / "actual_output.json"

        try:
            if not source_file.is_file():
                raise FileNotFoundError("source_url.txt is missing")

            url = source_file.read_text(encoding="utf-8-sig").strip()
            if not url:
                raise ValueError("source_url.txt is empty")

            output = extract_beds_output(url, scenario)

            if output_file.exists() and output_file.stat().st_size > 0:
                print(f"SKIPPED (existing output): {scenario}")
                skipped += 1
                continue

            write_json_safely(output_file, output)
            generated += 1

        except Exception as exc:
            failed.append((scenario, str(exc)))
            print(f"FAILED: {scenario}: {exc}")

    print("\nSummary")
    print(f"Scenarios: {len(EXPECTED_BEDS)}")
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {len(failed)}")


if __name__ == "__main__":
    main()
