from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


PROJECT_ROOT = Path(__file__).resolve().parents[5]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/recently_sold/"

SCENARIOS = {
    "checked/any": {
        "gar": {"value": True},
    },
    "checked/1-plus": {
        "gar": {"value": True},
        "parks": {"min": 1},
    },
    "checked/2-plus": {
        "gar": {"value": True},
        "parks": {"min": 2},
    },
    "checked/3-plus": {
        "gar": {"value": True},
        "parks": {"min": 3},
    },
    "checked/4-plus": {
        "gar": {"value": True},
        "parks": {"min": 4},
    },
    "unchecked/any": {},
    "unchecked/1-plus": {
        "parks": {"min": 1},
    },
    "unchecked/2-plus": {
        "parks": {"min": 2},
    },
    "unchecked/3-plus": {
        "parks": {"min": 3},
    },
    "unchecked/4-plus": {
        "parks": {"min": 4},
    },
}

SCOPED_KEYS = {"gar", "parks"}


def read_source_url(scenario_dir: Path) -> str:
    source_file = scenario_dir / "source_url.txt"

    if not source_file.is_file():
        raise FileNotFoundError(f"Missing source URL: {source_file}")

    url = source_file.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {source_file}")

    return url


def validate_source_url(url: str, scenario: str) -> None:
    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"{scenario}: URL must use HTTPS")

    if parsed.hostname != "www.zillow.com":
        raise ValueError(f"{scenario}: URL must use www.zillow.com")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario}: unexpected route {parsed.path!r}; "
            f"expected {EXPECTED_ROUTE!r}"
        )

    query = parse_qs(parsed.query, keep_blank_values=True)
    states = query.get("searchQueryState", [])

    if len(states) != 1:
        raise ValueError(
            f"{scenario}: expected exactly one searchQueryState parameter; "
            f"found {len(states)}"
        )

    try:
        decoded_state = json.loads(states[0])
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{scenario}: searchQueryState is not valid JSON"
        ) from exc

    if not isinstance(decoded_state, dict):
        raise ValueError(f"{scenario}: searchQueryState must be an object")

    filter_state = decoded_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError(f"{scenario}: filterState must be an object")


def extract_scoped_output(url: str, scenario: str) -> dict:
    query_state = extract_search_query_state(url)

    if not isinstance(query_state, dict):
        raise ValueError(
            f"{scenario}: adapter did not return a dictionary"
        )

    filter_state = query_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError(
            f"{scenario}: adapter returned an invalid filterState"
        )

    scoped_state = {
        key: filter_state[key]
        for key in SCOPED_KEYS
        if key in filter_state
    }

    return {
        "filter_state": scoped_state,
        "route": urlsplit(url).path,
    }


def atomic_write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = path.with_suffix(path.suffix + ".tmp")

    temporary_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    temporary_path.replace(path)


def write_or_validate(
    path: Path,
    expected_data: dict,
    label: str,
) -> str:
    if path.exists():
        if path.stat().st_size == 0:
            raise ValueError(
                f"{label}: refusing to overwrite an empty existing file: "
                f"{path}"
            )

        existing_data = json.loads(path.read_text(encoding="utf-8"))

        if existing_data != expected_data:
            raise ValueError(
                f"{label}: existing output does not match the "
                f"independently defined expected data: {path}"
            )

        return "skipped"

    atomic_write_json(path, expected_data)
    return "generated"


def main() -> int:
    counts = {
        "expected_generated": 0,
        "expected_skipped": 0,
        "actual_generated": 0,
        "actual_skipped": 0,
        "failed": 0,
    }

    print("GARAGE EVIDENCE OUTPUT GENERATOR")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Evidence folder: {Path(__file__).resolve().parent}")
    print()

    evidence_root = Path(__file__).resolve().parent

    for scenario, expected_filter_state in SCENARIOS.items():
        scenario_dir = evidence_root / scenario

        try:
            url = read_source_url(scenario_dir)
            validate_source_url(url, scenario)

            expected_output = {
                "filter_state": expected_filter_state,
                "route": EXPECTED_ROUTE,
            }

            actual_output = extract_scoped_output(url, scenario)

            # Do not write an actual output that contradicts the
            # independently defined expected state.
            if actual_output != expected_output:
                raise ValueError(
                    f"{scenario}: adapter output differs from "
                    f"the expected manifest.\n"
                    f"Expected: {json.dumps(expected_output, sort_keys=True)}\n"
                    f"Actual:   {json.dumps(actual_output, sort_keys=True)}"
                )

            expected_path = scenario_dir / "expected_output.json"
            actual_path = scenario_dir / "fixture" / "actual_output.json"

            expected_status = write_or_validate(
                expected_path,
                expected_output,
                f"{scenario} expected output",
            )

            actual_status = write_or_validate(
                actual_path,
                actual_output,
                f"{scenario} actual output",
            )

            counts[f"expected_{expected_status}"] += 1
            counts[f"actual_{actual_status}"] += 1

            print(
                f"PROCESSED: {scenario} "
                f"(expected: {expected_status}, actual: {actual_status})"
            )

        except Exception as exc:
            counts["failed"] += 1
            print(f"FAILED: {scenario}")
            print(f"  {type(exc).__name__}: {exc}")

    print()
    print("SUMMARY")
    print(f"Scenarios:          {len(SCENARIOS)}")
    print(f"Expected generated: {counts['expected_generated']}")
    print(f"Expected skipped:   {counts['expected_skipped']}")
    print(f"Actual generated:   {counts['actual_generated']}")
    print(f"Actual skipped:     {counts['actual_skipped']}")
    print(f"Failed:             {counts['failed']}")

    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())