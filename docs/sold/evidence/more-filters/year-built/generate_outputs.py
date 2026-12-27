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

# These are the three independently observed Year Built scenarios.
# Years are free-entry integers, not a predefined dropdown list.
SCENARIOS = {
    "max-only": {
        "built": {"max": 2025},
    },
    "min-only": {
        "built": {"min": 2000},
    },
    "min-and-max": {
        "built": {"max": 2025, "min": 2020},
    },
}

SCOPED_KEYS = {"built"}


def read_source_url(scenario_dir: Path) -> str:
    source_file = scenario_dir / "source_url.txt"

    if not source_file.is_file():
        raise FileNotFoundError(
            f"Missing source URL: {source_file}"
        )

    url = source_file.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(
            f"Empty source URL: {source_file}"
        )

    return url


def validate_source_url(url: str, scenario: str) -> None:
    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(
            f"{scenario}: URL must use HTTPS"
        )

    if parsed.hostname != "www.zillow.com":
        raise ValueError(
            f"{scenario}: URL must use www.zillow.com"
        )

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario}: unexpected route {parsed.path!r}; "
            f"expected {EXPECTED_ROUTE!r}"
        )

    query = parse_qs(
        parsed.query,
        keep_blank_values=True,
    )

    states = query.get("searchQueryState", [])

    if len(states) != 1:
        raise ValueError(
            f"{scenario}: expected exactly one "
            f"searchQueryState parameter; found {len(states)}"
        )

    try:
        decoded_state = json.loads(states[0])
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{scenario}: searchQueryState is not valid JSON"
        ) from exc

    if not isinstance(decoded_state, dict):
        raise ValueError(
            f"{scenario}: searchQueryState must be an object"
        )

    filter_state = decoded_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError(
            f"{scenario}: filterState must be an object"
        )


def validate_year_built_state(
    built_state: object,
    scenario: str,
) -> None:
    if not isinstance(built_state, dict):
        raise ValueError(
            f"{scenario}: built must be a JSON object"
        )

    if not built_state:
        raise ValueError(
            f"{scenario}: built must contain min and/or max"
        )

    unexpected_keys = set(built_state) - {"min", "max"}

    if unexpected_keys:
        raise ValueError(
            f"{scenario}: unexpected built keys: "
            f"{sorted(unexpected_keys)}"
        )

    for bound, value in built_state.items():
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(
                f"{scenario}: built.{bound} must be an integer; "
                f"received {value!r}"
            )

    minimum = built_state.get("min")
    maximum = built_state.get("max")

    if (
        minimum is not None
        and maximum is not None
        and minimum > maximum
    ):
        raise ValueError(
            f"{scenario}: minimum year cannot exceed maximum year"
        )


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

    if "built" not in scoped_state:
        raise ValueError(
            f"{scenario}: adapter output does not contain built"
        )

    validate_year_built_state(
        scoped_state["built"],
        scenario,
    )

    return {
        "filter_state": scoped_state,
        "route": urlsplit(url).path,
    }


def atomic_write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = path.with_suffix(
        path.suffix + ".tmp"
    )

    temporary_path.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
        ) + "\n",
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
                f"{label}: refusing to overwrite an empty "
                f"existing file: {path}"
            )

        existing_data = json.loads(
            path.read_text(encoding="utf-8")
        )

        if existing_data != expected_data:
            raise ValueError(
                f"{label}: existing output does not match "
                f"the independently defined expected data: {path}"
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

    evidence_root = Path(__file__).resolve().parent

    print("YEAR BUILT EVIDENCE OUTPUT GENERATOR")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Evidence folder: {evidence_root}")
    print()

    for scenario, expected_filter_state in SCENARIOS.items():
        scenario_dir = evidence_root / scenario

        try:
            url = read_source_url(scenario_dir)

            validate_source_url(
                url,
                scenario,
            )

            # Validate the independently defined expected state.
            validate_year_built_state(
                expected_filter_state["built"],
                scenario,
            )

            expected_output = {
                "filter_state": expected_filter_state,
                "route": EXPECTED_ROUTE,
            }

            actual_output = extract_scoped_output(
                url,
                scenario,
            )

            # Never generate outputs when the adapter contradicts
            # the independently defined expected manifest.
            if actual_output != expected_output:
                raise ValueError(
                    f"{scenario}: adapter output differs "
                    f"from the expected manifest.\n"
                    f"Expected: "
                    f"{json.dumps(expected_output, sort_keys=True)}\n"
                    f"Actual:   "
                    f"{json.dumps(actual_output, sort_keys=True)}"
                )

            expected_path = (
                scenario_dir / "expected_output.json"
            )

            actual_path = (
                scenario_dir
                / "fixture"
                / "actual_output.json"
            )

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

            counts[
                f"expected_{expected_status}"
            ] += 1

            counts[
                f"actual_{actual_status}"
            ] += 1

            print(
                f"PROCESSED: {scenario} "
                f"(expected: {expected_status}, "
                f"actual: {actual_status})"
            )

        except Exception as exc:
            counts["failed"] += 1

            print(f"FAILED: {scenario}")
            print(
                f"  {type(exc).__name__}: {exc}"
            )

    print()
    print("SUMMARY")
    print(f"Scenarios:          {len(SCENARIOS)}")
    print(
        f"Expected generated: "
        f"{counts['expected_generated']}"
    )
    print(
        f"Expected skipped:   "
        f"{counts['expected_skipped']}"
    )
    print(
        f"Actual generated:   "
        f"{counts['actual_generated']}"
    )
    print(
        f"Actual skipped:     "
        f"{counts['actual_skipped']}"
    )
    print(f"Failed:             {counts['failed']}")

    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
