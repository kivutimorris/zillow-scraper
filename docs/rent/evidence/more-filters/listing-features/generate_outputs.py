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

SCENARIOS = {
    "accept-applications-checked": {
        "app": {"value": True},
    },
    "accept-applications-unchecked": {},
    "tour-scheduling-checked": {
        "ita": {"value": True},
    },
    "tour-scheduling-unchecked": {},
    "both-checked": {
        "app": {"value": True},
        "ita": {"value": True},
    },
    "applications-checked-tour-unchecked": {
        "app": {"value": True},
    },
}

ALLOWED_KEYS = {"app", "ita"}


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
        raise ValueError(f"Adapter returned invalid state: {scenario}")

    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError(
            f"URL has no valid filterState object: {scenario}"
        )

    unexpected_keys = set(filter_state) & ALLOWED_KEYS
    scoped_filter_state = {}

    for key in unexpected_keys:
        value = filter_state[key]

        if value != {"value": True}:
            raise ValueError(
                f"Unexpected {key} value in {scenario}: {value!r}"
            )

        scoped_filter_state[key] = value

    expected_state = SCENARIOS[scenario]

    if scoped_filter_state != expected_state:
        raise ValueError(
            f"URL evidence mismatch for {scenario}.\n"
            f"Expected: {json.dumps(expected_state, indent=2)}\n"
            f"Actual:   {json.dumps(scoped_filter_state, indent=2)}"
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

        if actual_path.exists():
            print(f"SKIPPED (already exists): {actual_path}")
            continue

        url = read_source_url(source_path)
        actual = extract_scoped_output(url, scenario)
        expected = load_json(expected_path)

        if actual != expected:
            raise ValueError(
                f"Expected output mismatch for {scenario}.\n"
                f"Expected: {json.dumps(expected, indent=2)}\n"
                f"Actual:   {json.dumps(actual, indent=2)}"
            )

        write_json_atomically(actual_path, actual)

        print(f"GENERATED: {actual_path}")
        generated += 1

    print(f"\nGeneration complete. New outputs: {generated}")


if __name__ == "__main__":
    main()