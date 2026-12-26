from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parents[4]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


ROUTE = "/homes/for_rent/"
FILTER_KEY = "3d"

SCENARIOS = {
    "3d-tour-checked": {"value": True},
    "3d-tour-unchecked": None,
}


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8-sig") as file:
        return json.load(file)


def read_source_url(path: Path) -> str:
    url = path.read_text(encoding="utf-8-sig").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"Source URL must use HTTPS: {path}")

    if parsed.hostname not in {"www.zillow.com", "zillow.com"}:
        raise ValueError(f"Unexpected Zillow hostname: {parsed.hostname}")

    if parsed.path != ROUTE:
        raise ValueError(
            f"Unexpected route in {path}: {parsed.path!r}"
        )

    if not parsed.query:
        raise ValueError(f"Source URL has no query string: {path}")

    return url


def extract_scoped_output(url: str, scenario: str) -> dict:
    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise ValueError(f"Adapter returned an invalid state: {scenario}")

    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError(
            f"URL has no valid filterState object: {scenario}"
        )

    scoped_filter_state = {}

    if FILTER_KEY in filter_state:
        value = filter_state[FILTER_KEY]

        if value != {"value": True}:
            raise ValueError(
                f"Unexpected {FILTER_KEY} value in {scenario}: {value!r}"
            )

        scoped_filter_state[FILTER_KEY] = value

    expected_value = SCENARIOS[scenario]

    if expected_value is None and FILTER_KEY in scoped_filter_state:
        raise ValueError(
            f"{scenario} must omit {FILTER_KEY}, not set it to false"
        )

    if expected_value is not None:
        if scoped_filter_state.get(FILTER_KEY) != expected_value:
            raise ValueError(
                f"{scenario} must contain {FILTER_KEY}={expected_value!r}"
            )

    return {
        "route": ROUTE,
        "filter_state": scoped_filter_state,
    }


def write_json_atomically(path: Path, data: dict) -> None:
    if path.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing output: {path}"
        )

    temporary_path = path.with_name(
        f".{path.name}.{uuid4().hex}.tmp"
    )

    try:
        temporary_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        if path.exists():
            raise FileExistsError(
                f"Output appeared during generation: {path}"
            )

        temporary_path.replace(path)

    finally:
        if temporary_path.exists():
            temporary_path.unlink()


def main() -> None:
    generated = 0

    for scenario in SCENARIOS:
        scenario_dir = ROOT / scenario
        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        for required in (source_path, expected_path):
            if not required.is_file():
                raise FileNotFoundError(
                    f"Required evidence file is missing: {required}"
                )

        actual_path.parent.mkdir(parents=True, exist_ok=True)

        if actual_path.exists():
            print(f"SKIPPED (already exists): {actual_path}")
            continue

        url = read_source_url(source_path)
        actual = extract_scoped_output(url, scenario)
        expected = load_json(expected_path)

        if actual != expected:
            raise ValueError(
                f"Evidence mismatch for {scenario}.\n"
                f"Expected: {json.dumps(expected, indent=2)}\n"
                f"Actual:   {json.dumps(actual, indent=2)}"
            )

        write_json_atomically(actual_path, actual)

        print(f"GENERATED: {actual_path}")
        generated += 1

    print(f"\nGeneration complete. New outputs: {generated}")


if __name__ == "__main__":
    main()