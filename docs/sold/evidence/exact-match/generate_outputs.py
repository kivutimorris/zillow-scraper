import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/recently_sold/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

# Independent expected-state manifest.
EXPECTED_SCENARIOS = {
    "checked": {
        "studio": {"min": 0, "max": 0},
        "1-bedroom": {"min": 1, "max": 1},
        "2-bedroom": {"min": 2, "max": 2},
        "3-bedroom": {"min": 3, "max": 3},
        "4-bedroom": {"min": 4, "max": 4},
        "5-bedroom": {"min": 5, "max": 5},
    },
    "unchecked": {
        "any": None,
        "1-plus": {"min": 1},
        "2-plus": {"min": 2},
        "3-plus": {"min": 3},
        "4-plus": {"min": 4},
        "5-plus": {"min": 5},
    },
}


def write_json_safely(path: Path, data: dict) -> str:
    """Create a JSON file without overwriting an existing file."""
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and path.stat().st_size > 0:
        return "SKIPPED (existing output)"

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")

        os.replace(temp_name, path)
    except Exception:
        if os.path.exists(temp_name):
            os.remove(temp_name)
        raise

    return "GENERATED"


def read_source_url(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {path}")

    parts = urlsplit(url)

    if parts.scheme != "https":
        raise ValueError(f"Expected HTTPS URL: {path}")

    if parts.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected Zillow host: {parts.hostname}")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route in {path}: {parts.path}"
        )

    return url


def extract_actual_output(url: str, expected_beds):
    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise TypeError("Adapter did not return a dictionary.")

    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise TypeError("searchQueryState.filterState is missing or invalid.")

    actual_beds = filter_state.get("beds")

    if expected_beds is None:
        if "beds" in filter_state:
            raise AssertionError(
                f"Expected beds to be omitted, got: {actual_beds!r}"
            )
        scoped_state = {}
    else:
        if not isinstance(actual_beds, dict):
            raise AssertionError(
                f"Expected beds object, got: {actual_beds!r}"
            )

        if actual_beds != expected_beds:
            raise AssertionError(
                f"Beds mismatch. Expected {expected_beds!r}, "
                f"got {actual_beds!r}"
            )

        for key, value in expected_beds.items():
            if type(actual_beds.get(key)) is not int:
                raise AssertionError(
                    f"beds.{key} must be an integer."
                )

            if actual_beds[key] != value:
                raise AssertionError(
                    f"Unexpected beds.{key}: {actual_beds[key]!r}"
                )

        scoped_state = {"beds": actual_beds}

    return {
        "route": EXPECTED_ROUTE,
        "filter_state": scoped_state,
    }


def main():
    generated = 0
    skipped = 0
    failed = []

    for group, scenarios in EXPECTED_SCENARIOS.items():
        for scenario, expected_beds in scenarios.items():
            scenario_dir = Path(__file__).resolve().parent / group / scenario
            source_path = scenario_dir / "source_url.txt"

            try:
                url = read_source_url(source_path)

                expected_output = {
                    "route": EXPECTED_ROUTE,
                    "filter_state": (
                        {} if expected_beds is None
                        else {"beds": expected_beds}
                    ),
                }

                actual_output = extract_actual_output(
                    url,
                    expected_beds,
                )

                expected_status = write_json_safely(
                    scenario_dir / "expected_output.json",
                    expected_output,
                )

                actual_status = write_json_safely(
                    scenario_dir / "fixture" / "actual_output.json",
                    actual_output,
                )

                for status in (expected_status, actual_status):
                    if status == "GENERATED":
                        generated += 1
                    else:
                        skipped += 1

                print(
                    f"PASS: {group}\\{scenario} "
                    f"| expected: {expected_status} "
                    f"| actual: {actual_status}"
                )

            except Exception as exc:
                failed.append((group, scenario, str(exc)))
                print(f"FAIL: {group}\\{scenario} | {exc}")

    print("\nSummary")
    print(f"Scenarios: {sum(len(v) for v in EXPECTED_SCENARIOS.values())}")
    print(f"Files generated: {generated}")
    print(f"Files skipped: {skipped}")
    print(f"Failures: {len(failed)}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()