from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[5]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/recently_sold/"
EVIDENCE_ROOT = Path(__file__).resolve().parent

EXPECTED_FILTER_STATES: dict[str, dict[str, Any]] = {
    "any": {},
    "1-plus": {"parks": {"min": 1}},
    "2-plus": {"parks": {"min": 2}},
    "3-plus": {"parks": {"min": 3}},
    "4-plus": {"parks": {"min": 4}},
}

EXPECTED_SCENARIOS: dict[str, dict[str, Any]] = {
    scenario: {
        "route": EXPECTED_ROUTE,
        "filter_state": filter_state,
    }
    for scenario, filter_state in EXPECTED_FILTER_STATES.items()
}


def read_source_url(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"URL must use HTTPS: {path}")

    if parsed.hostname not in {"zillow.com", "www.zillow.com"}:
        raise ValueError(f"URL is not a Zillow URL: {path}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route in {path}: "
            f"{parsed.path!r}; expected {EXPECTED_ROUTE!r}"
        )

    query_values = parse_qs(parsed.query, keep_blank_values=True)

    if len(query_values.get("searchQueryState", [])) != 1:
        raise ValueError(
            f"Expected exactly one searchQueryState parameter: {path}"
        )

    return url


def atomic_write_json(path: Path, data: dict[str, Any]) -> bool:
    """
    Write JSON atomically.

    Existing non-empty files are preserved and never overwritten.
    Returns True when a new file is written, False when skipped.
    """
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and path.stat().st_size > 0:
        return False

    content = json.dumps(
        data,
        indent=2,
        sort_keys=True,
        ensure_ascii=False,
    ) + "\n"

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
        text=True,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)

        os.replace(temporary_name, path)

    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise

    return True


def extract_actual_output(url: str) -> dict[str, Any]:
    parsed = urlsplit(url)
    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise TypeError("Adapter did not return a dictionary.")

    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise TypeError(
            "searchQueryState.filterState is missing or invalid."
        )

    # This evidence covers Parking spots only.
    # The separate garage key (gar) is intentionally excluded.
    scoped_filter_state: dict[str, Any] = {}

    if "parks" in filter_state:
        scoped_filter_state["parks"] = filter_state["parks"]

    return {
        "route": parsed.path,
        "filter_state": scoped_filter_state,
    }


def main() -> int:
    generated_expected = 0
    generated_actual = 0
    skipped_expected = 0
    skipped_actual = 0
    failures: list[str] = []

    for scenario, expected_output in EXPECTED_SCENARIOS.items():
        scenario_dir = EVIDENCE_ROOT / scenario

        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        try:
            url = read_source_url(source_path)
            actual_output = extract_actual_output(url)

            # Refuse to generate fixtures from unexpected URL behavior.
            if actual_output != expected_output:
                raise AssertionError(
                    "Adapter output does not match the independent "
                    f"evidence manifest.\n"
                    f"Expected: {json.dumps(expected_output, sort_keys=True)}\n"
                    f"Actual:   {json.dumps(actual_output, sort_keys=True)}"
                )

            if atomic_write_json(expected_path, expected_output):
                generated_expected += 1
            else:
                skipped_expected += 1

            if atomic_write_json(actual_path, actual_output):
                generated_actual += 1
            else:
                skipped_actual += 1

            print(f"PROCESSED: {scenario}")

        except Exception as exc:
            failures.append(f"{scenario}: {exc}")
            print(f"FAILED: {scenario}: {exc}")

    print()
    print(f"Scenarios:          {len(EXPECTED_SCENARIOS)}")
    print(f"Expected generated: {generated_expected}")
    print(f"Expected skipped:   {skipped_expected}")
    print(f"Actual generated:   {generated_actual}")
    print(f"Actual skipped:     {skipped_actual}")
    print(f"Failed:             {len(failures)}")

    if failures:
        print("\nFailure details:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
