import json
import os
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import sys

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/recently_sold/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

PROPERTY_TYPE_KEYS = ("sf", "tow", "mf", "con", "land", "apa", "manu", "apco")

FALSE_STATE = {key: {"value": False} for key in PROPERTY_TYPE_KEYS}

EXPECTED_SCENARIOS = {
    "all-selected": {},
    "all-deselected": FALSE_STATE,
    "houses": {
        **{key: {"value": False} for key in PROPERTY_TYPE_KEYS if key != "sf"},
    },
    "townhomes": {
        **{key: {"value": False} for key in PROPERTY_TYPE_KEYS if key != "tow"},
    },
    "multi-family": {
        **{key: {"value": False} for key in PROPERTY_TYPE_KEYS if key != "mf"},
    },
    "condos-co-ops": {
        **{key: {"value": False} for key in PROPERTY_TYPE_KEYS if key not in {"con", "apco"}},
    },
    "lots-land": {
        **{key: {"value": False} for key in PROPERTY_TYPE_KEYS if key != "land"},
    },
    "apartments": {
        **{key: {"value": False} for key in PROPERTY_TYPE_KEYS if key not in {"apa", "apco"}},
    },
    "manufactured": {
        **{key: {"value": False} for key in PROPERTY_TYPE_KEYS if key != "manu"},
    },
}


def atomic_write_json(path: Path, data: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and path.stat().st_size > 0:
        return "SKIPPED"

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{path.stem}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")

        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise

    return "GENERATED"


def read_and_validate_url(source_path: Path) -> str:
    url = source_path.read_text(encoding="utf-8").strip()
    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError("Source URL must use HTTPS.")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected Zillow host: {parsed.hostname!r}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(f"Unexpected route: {parsed.path!r}")

    query = parse_qs(parsed.query, keep_blank_values=True)
    if len(query.get("searchQueryState", [])) != 1:
        raise ValueError("Expected exactly one searchQueryState parameter.")

    return url


def extract_actual_output(url: str) -> dict:
    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise ValueError("Adapter did not return a dictionary.")

    filter_state = state.get("filterState")
    if not isinstance(filter_state, dict):
        raise ValueError("searchQueryState.filterState is missing or invalid.")

    scoped_state = {
        key: filter_state[key]
        for key in PROPERTY_TYPE_KEYS
        if key in filter_state
    }

    for key, value in scoped_state.items():
        if not isinstance(value, dict) or type(value.get("value")) is not bool:
            raise ValueError(f"Invalid Boolean state for {key!r}: {value!r}")

    return {
        "route": EXPECTED_ROUTE,
        "filter_state": scoped_state,
    }


def build_expected_output(expected_filter_state: dict) -> dict:
    return {
        "route": EXPECTED_ROUTE,
        "filter_state": expected_filter_state,
    }


def main() -> int:
    root = Path(__file__).resolve().parent
    generated = 0
    skipped = 0
    failures = []

    for scenario, expected_filter_state in EXPECTED_SCENARIOS.items():
        scenario_dir = root / scenario
        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        try:
            if not source_path.is_file():
                raise FileNotFoundError(f"Missing source URL: {source_path}")

            url = read_and_validate_url(source_path)
            actual_output = extract_actual_output(url)
            expected_output = build_expected_output(expected_filter_state)

            if actual_output != expected_output:
                raise ValueError(
                    "Observed URL state does not match the approved manifest.\n"
                    f"Expected: {json.dumps(expected_output, sort_keys=True)}\n"
                    f"Actual:   {json.dumps(actual_output, sort_keys=True)}"
                )

            expected_status = atomic_write_json(expected_path, expected_output)
            actual_status = atomic_write_json(actual_path, actual_output)

            for status in (expected_status, actual_status):
                if status == "GENERATED":
                    generated += 1
                else:
                    skipped += 1

            print(
                f"PASS: {scenario} | "
                f"expected: {expected_status} | actual: {actual_status}"
            )

        except Exception as exc:
            failures.append((scenario, str(exc)))
            print(f"FAIL: {scenario} | {exc}")

    print("\nSummary")
    print(f"Scenarios: {len(EXPECTED_SCENARIOS)}")
    print(f"Files generated: {generated}")
    print(f"Files skipped: {skipped}")
    print(f"Failures: {len(failures)}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
