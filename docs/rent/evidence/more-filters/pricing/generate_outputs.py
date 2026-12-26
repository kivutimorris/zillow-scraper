from __future__ import annotations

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

ROUTE = "/homes/for_rent/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}
ALLOWED_KEYS = {"promo", "stl"}

SCENARIOS = {
    "deals-special-offers-checked": {"promo": {"value": True}},
    "deals-special-offers-unchecked": {},
    "short-term-lease-checked": {"stl": {"value": True}},
    "short-term-lease-unchecked": {},
    "both-checked": {
        "promo": {"value": True},
        "stl": {"value": True},
    },
    "both-unchecked": {},
}

class EvidenceError(Exception):
    pass

def read_json(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8-sig") as file:
            value = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise EvidenceError(f"Cannot read JSON file {path}: {exc}") from exc

    if not isinstance(value, dict):
        raise EvidenceError(f"Expected a JSON object in {path}")

    return value

def read_source_url(path: Path) -> str:
    try:
        url = path.read_text(encoding="utf-8-sig").strip()
    except OSError as exc:
        raise EvidenceError(f"Cannot read source URL {path}: {exc}") from exc

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise EvidenceError(f"Source URL must use HTTPS: {path}")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise EvidenceError(f"Unexpected Zillow hostname: {path}")

    if parsed.path != ROUTE:
        raise EvidenceError(f"Unexpected route in {path}: {parsed.path}")

    if not parsed.query:
        raise EvidenceError(f"Source URL has no query string: {path}")

    return url

def extract_scoped_output(url: str) -> dict:
    try:
        state = extract_search_query_state(url)
    except Exception as exc:
        raise EvidenceError(f"Could not extract Zillow URL state: {exc}") from exc

    if not isinstance(state, dict):
        raise EvidenceError("Extracted search state is not a JSON object")

    filter_state = state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise EvidenceError("filterState must be a JSON object")

    scoped = {
        key: filter_state[key]
        for key in sorted(ALLOWED_KEYS)
        if key in filter_state
    }

    for key, value in scoped.items():
        if value != {"value": True}:
            raise EvidenceError(f"Unexpected value for {key}: {value!r}")

    return {
        "route": ROUTE,
        "filter_state": scoped,
    }

def write_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        raise EvidenceError(f"Refusing to overwrite existing output: {path}")

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(
            fd, "w", encoding="utf-8", newline="\n"
        ) as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except OSError:
            pass
        raise

def generate_scenario(name: str, expected_filter_state: dict) -> None:
    scenario_dir = ROOT / name
    source_path = scenario_dir / "source_url.txt"
    expected_path = scenario_dir / "expected_output.json"
    actual_path = scenario_dir / "fixture" / "actual_output.json"

    for path in (source_path, expected_path):
        if not path.is_file():
            raise EvidenceError(f"Required file is missing: {path}")

    url = read_source_url(source_path)
    expected = read_json(expected_path)

    required_expected = {
        "route": ROUTE,
        "filter_state": expected_filter_state,
    }

    if expected != required_expected:
        raise EvidenceError(
            f"{name}: expected_output.json does not match "
            "the approved scenario definition"
        )

    actual = extract_scoped_output(url)

    if actual != expected:
        raise EvidenceError(
            f"{name}: captured URL state does not match expected output.\n"
            f"Expected: {json.dumps(expected, indent=2)}\n"
            f"Actual:   {json.dumps(actual, indent=2)}"
        )

    write_json_atomic(actual_path, actual)
    print(f"Generated: {actual_path.relative_to(ROOT)}")

def main() -> int:
    try:
        for name, expected_filter_state in SCENARIOS.items():
            generate_scenario(name, expected_filter_state)
    except EvidenceError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(f"\nSuccessfully generated {len(SCENARIOS)} actual outputs.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
