import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parents[4]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

EXPECTED_ROUTE = "/homes/for_rent/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

SCENARIO_EXPECTATIONS = {
    "include": None,
    "dont-show": "e",
    "only-show": "o",
}

FILTER_KEY = "55plus"

def load_json(path):
    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)

def validate_source_url(source_url, scenario_name):
    parsed = urlsplit(source_url)

    if parsed.scheme != "https":
        raise ValueError(f"{scenario_name}: source URL must use HTTPS")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(
            f"{scenario_name}: unexpected Zillow hostname: {parsed.hostname}"
        )

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario_name}: expected route {EXPECTED_ROUTE!r}, "
            f"got {parsed.path!r}"
        )

    if not parsed.query:
        raise ValueError(f"{scenario_name}: source URL has no query string")

def extract_scoped_output(source_url, scenario_name):
    validate_source_url(source_url, scenario_name)

    state = extract_search_query_state(source_url)

    if not isinstance(state, dict):
        raise ValueError(f"{scenario_name}: adapter did not return a dictionary")

    source_filter_state = state.get("filterState")

    if not isinstance(source_filter_state, dict):
        raise ValueError(
            f"{scenario_name}: extracted filterState is missing or invalid"
        )

    expected_value = SCENARIO_EXPECTATIONS[scenario_name]

    if FILTER_KEY not in source_filter_state:
        if expected_value is not None:
            raise ValueError(
                f"{scenario_name}: expected {FILTER_KEY} value "
                f"{expected_value!r}, but the key is omitted"
            )
        scoped_filter_state = {}
    else:
        captured_filter = source_filter_state[FILTER_KEY]

        if expected_value is None:
            raise ValueError(
                f"{scenario_name}: expected {FILTER_KEY} to be omitted, "
                f"but it is present"
            )

        if not isinstance(captured_filter, dict):
            raise ValueError(
                f"{scenario_name}: {FILTER_KEY} must be a dictionary"
            )

        if captured_filter != {"value": expected_value}:
            raise ValueError(
                f"{scenario_name}: expected "
                f"{{'value': {expected_value!r}}}, got {captured_filter!r}"
            )

        if not isinstance(captured_filter.get("value"), str):
            raise ValueError(
                f"{scenario_name}: {FILTER_KEY}.value must be a string"
            )

        scoped_filter_state = {
            FILTER_KEY: {"value": captured_filter["value"]},
        }

    return {
        "route": EXPECTED_ROUTE,
        "filter_state": scoped_filter_state,
    }

def write_json_atomically(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(
            file_descriptor, "w", encoding="utf-8", newline="\n"
        ) as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise

def main():
    scenario_dirs = sorted(
        path
        for path in ROOT.iterdir()
        if path.is_dir()
        and (path / "source_url.txt").is_file()
        and (path / "expected_output.json").is_file()
    )

    if not scenario_dirs:
        raise RuntimeError(
            "No scenario folders containing source and expected files were found"
        )

    discovered = {path.name for path in scenario_dirs}
    expected = set(SCENARIO_EXPECTATIONS)

    if discovered != expected:
        raise RuntimeError(
            "Scenario folders do not match expectations. "
            f"Expected {sorted(expected)}, found {sorted(discovered)}"
        )

    for scenario_dir in scenario_dirs:
        scenario_name = scenario_dir.name
        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        source_url = source_path.read_text(encoding="utf-8-sig").strip()
        extracted = extract_scoped_output(source_url, scenario_name)
        expected_output = load_json(expected_path)

        if extracted != expected_output:
            raise ValueError(
                f"{scenario_name}: extracted output does not match "
                f"{expected_path}\n"
                f"Expected: {expected_output!r}\n"
                f"Extracted: {extracted!r}"
            )

        if actual_path.exists():
            existing_output = load_json(actual_path)
            if existing_output != expected_output:
                raise ValueError(
                    f"{scenario_name}: existing actual output differs from "
                    f"expected output; refusing to overwrite it"
                )
            print(f"SKIP (already exists and matches): {actual_path}")
            continue

        write_json_atomically(actual_path, extracted)
        print(f"CREATED: {actual_path}")

    print("\nSenior Housing fixture generation completed successfully.")

if __name__ == "__main__":
    main()
