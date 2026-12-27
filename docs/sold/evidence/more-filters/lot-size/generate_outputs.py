from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


# ---------------------------------------------------------------------
# Repository paths
# ---------------------------------------------------------------------

EVIDENCE_DIR = Path(__file__).resolve().parent
REPO_ROOT = Path(__file__).resolve().parents[5]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/recently_sold/"


# ---------------------------------------------------------------------
# Independent lot-size manifest
#
# Values are square feet.
# 1 acre = 43,560 square feet.
# ---------------------------------------------------------------------

LOT_SIZE_VALUES = {
    "1000": 1000,
    "2000": 2000,
    "3000": 3000,
    "4000": 4000,
    "5000": 5000,
    "7500": 7500,
    "1-4acre": 10890,
    "1-2acre": 21780,
    "1acre": 43560,
    "2acre": 87120,
    "5acre": 217800,
    "10acre": 435600,
    "20acre": 871200,
    "50acre": 2178000,
    "100acre": 4356000,
}


# ---------------------------------------------------------------------
# Scenario manifest
#
# Each scenario maps to its independently expected filter state.
# An empty dictionary means the lot filter must be omitted.
# ---------------------------------------------------------------------

MANIFEST: dict[str, dict] = {}

for scenario_name, square_feet in LOT_SIZE_VALUES.items():
    MANIFEST[f"max-only/{scenario_name}"] = {
        "lot": {
            "max": square_feet,
        }
    }

MANIFEST["max-only/no-max"] = {}

for scenario_name, square_feet in LOT_SIZE_VALUES.items():
    MANIFEST[f"min-only/{scenario_name}"] = {
        "lot": {
            "min": square_feet,
        }
    }

MANIFEST["min-only/no-min"] = {}

MANIFEST["min-and-max"] = {
    "lot": {
        "max": 4356000,
        "min": 435600,
    }
}


# ---------------------------------------------------------------------
# JSON and file helpers
# ---------------------------------------------------------------------

def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json_atomic(path: Path, payload: dict) -> None:
    """
    Write JSON atomically using a temporary file in the same directory.
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(path.suffix + ".tmp")

    with temporary_path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(
            payload,
            file,
            indent=2,
            ensure_ascii=False,
        )
        file.write("\n")

    temporary_path.replace(path)


def write_or_verify(path: Path, payload: dict) -> str:
    """
    Create a missing or empty output.

    Existing populated files are never overwritten:
    - matching JSON: skipped
    - different JSON: reported as a mismatch
    - invalid JSON: reported as an error
    """
    if path.exists() and path.stat().st_size > 0:
        try:
            existing_payload = read_json(path)
        except (json.JSONDecodeError, OSError) as exc:
            raise ValueError(
                f"Existing output cannot be read as valid JSON: {path}: {exc}"
            ) from exc

        if existing_payload == payload:
            return "skipped"

        raise ValueError(
            f"Existing populated output differs from the generated result: {path}"
        )

    write_json_atomic(path, payload)
    return "generated"


# ---------------------------------------------------------------------
# Source URL validation
# ---------------------------------------------------------------------

def load_source_url(scenario_dir: Path) -> str:
    source_path = scenario_dir / "source_url.txt"

    if not source_path.is_file():
        raise FileNotFoundError(f"Missing source URL: {source_path}")

    url = source_path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {source_path}")

    return url


def validate_source_url(url: str, scenario_name: str) -> None:
    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(
            f"{scenario_name}: expected HTTPS URL, got {parsed.scheme!r}"
        )

    if parsed.hostname != "www.zillow.com":
        raise ValueError(
            f"{scenario_name}: unexpected host {parsed.hostname!r}"
        )

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario_name}: expected route {EXPECTED_ROUTE!r}, "
            f"got {parsed.path!r}"
        )

    query_parameters = parse_qs(
        parsed.query,
        keep_blank_values=True,
    )

    if len(query_parameters.get("searchQueryState", [])) != 1:
        raise ValueError(
            f"{scenario_name}: URL must contain exactly one searchQueryState"
        )


# ---------------------------------------------------------------------
# Adapter extraction and lot-filter validation
# ---------------------------------------------------------------------

def extract_scoped_filter_state(url: str) -> dict:
    """
    Extract the raw searchQueryState through the shared URL adapter.

    Only the lot-size filter is retained. Other Zillow filters in the
    source URL are intentionally excluded from this evidence scope.
    """
    search_state = extract_search_query_state(url)

    if not isinstance(search_state, dict):
        raise TypeError(
            "extract_search_query_state() must return a dictionary"
        )

    filter_state = search_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise TypeError("searchQueryState.filterState must be a dictionary")

    lot_state = filter_state.get("lot")

    if lot_state is None:
        return {}

    if not isinstance(lot_state, dict):
        raise TypeError("The lot filter must be a dictionary")

    unexpected_keys = set(lot_state) - {"min", "max"}

    if unexpected_keys:
        raise ValueError(
            f"Unexpected lot filter keys: {sorted(unexpected_keys)}"
        )

    for bound_name, value in lot_state.items():
        # bool is a subclass of int, so use an exact type check.
        if type(value) is not int:
            raise TypeError(
                f"lot.{bound_name} must be an integer; "
                f"received {value!r} ({type(value).__name__})"
            )

    return {"lot": lot_state}


def build_output(route: str, filter_state: dict) -> dict:
    return {
        "filter_state": filter_state,
        "route": route,
    }


# ---------------------------------------------------------------------
# Manifest and scenario validation
# ---------------------------------------------------------------------

def validate_manifest() -> None:
    expected_count = 33

    if len(MANIFEST) != expected_count:
        raise AssertionError(
            f"Manifest should contain {expected_count} scenarios; "
            f"found {len(MANIFEST)}"
        )

    for scenario_name, filter_state in MANIFEST.items():
        if not isinstance(filter_state, dict):
            raise TypeError(
                f"{scenario_name}: manifest filter state must be a dictionary"
            )

        lot_state = filter_state.get("lot")

        if lot_state is None:
            continue

        if not isinstance(lot_state, dict):
            raise TypeError(
                f"{scenario_name}: lot state must be a dictionary"
            )

        for bound_name, value in lot_state.items():
            if bound_name not in {"min", "max"}:
                raise ValueError(
                    f"{scenario_name}: unsupported lot bound {bound_name!r}"
                )

            if type(value) is not int:
                raise TypeError(
                    f"{scenario_name}: lot.{bound_name} must be an integer"
                )


def validate_scenario_directory(scenario_name: str) -> Path:
    scenario_dir = EVIDENCE_DIR / scenario_name

    if not scenario_dir.is_dir():
        raise FileNotFoundError(
            f"Missing scenario directory: {scenario_dir}"
        )

    return scenario_dir


# ---------------------------------------------------------------------
# Main generation process
# ---------------------------------------------------------------------

def generate_outputs() -> int:
    validate_manifest()

    generated_expected = 0
    generated_actual = 0
    skipped_expected = 0
    skipped_actual = 0
    failed = 0

    print(f"Evidence directory: {EVIDENCE_DIR}")
    print(f"Repository root:    {REPO_ROOT}")
    print(f"Manifest scenarios: {len(MANIFEST)}")
    print()

    for scenario_name, expected_filter_state in MANIFEST.items():
        print(f"[SCENARIO] {scenario_name}")

        try:
            scenario_dir = validate_scenario_directory(scenario_name)

            source_url = load_source_url(scenario_dir)
            validate_source_url(source_url, scenario_name)

            # Build expected output independently from the manifest.
            expected_output = build_output(
                route=EXPECTED_ROUTE,
                filter_state=expected_filter_state,
            )

            # Build actual output using the shared URL-state adapter.
            actual_filter_state = extract_scoped_filter_state(source_url)

            actual_output = build_output(
                route=urlsplit(source_url).path,
                filter_state=actual_filter_state,
            )

            # Stop before writing if the observed URL contradicts the
            # independent expected manifest.
            if actual_output != expected_output:
                raise AssertionError(
                    "Adapter output does not match the independent manifest.\n"
                    f"Expected: {json.dumps(expected_output, sort_keys=True)}\n"
                    f"Actual:   {json.dumps(actual_output, sort_keys=True)}"
                )

            expected_path = scenario_dir / "expected_output.json"
            actual_path = scenario_dir / "fixture" / "actual_output.json"

            expected_status = write_or_verify(
                expected_path,
                expected_output,
            )

            actual_status = write_or_verify(
                actual_path,
                actual_output,
            )

            if expected_status == "generated":
                generated_expected += 1
            else:
                skipped_expected += 1

            if actual_status == "generated":
                generated_actual += 1
            else:
                skipped_actual += 1

            print(
                f"  Expected: {expected_status} | "
                f"Actual: {actual_status}"
            )

        except Exception as exc:
            failed += 1
            print(f"  FAILED: {exc}")

        print()

    print("=" * 65)
    print("LOT SIZE OUTPUT GENERATION SUMMARY")
    print("=" * 65)
    print(f"Scenarios processed:  {len(MANIFEST)}")
    print(f"Expected generated:   {generated_expected}")
    print(f"Expected skipped:     {skipped_expected}")
    print(f"Actual generated:     {generated_actual}")
    print(f"Actual skipped:       {skipped_actual}")
    print(f"Failed:               {failed}")
    print("=" * 65)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(generate_outputs())