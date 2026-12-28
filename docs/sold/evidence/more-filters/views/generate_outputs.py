from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from filter.functions.url_state_adapter import extract_search_query_state


EVIDENCE_ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"

VIEW_KEYS = {
    "cityv",
    "mouv",
    "parkv",
    "watv",
}


def discover_scenarios() -> list[Path]:
    return sorted(
        (
            path.parent
            for path in EVIDENCE_ROOT.rglob("source_url.txt")
            if path.parent != EVIDENCE_ROOT
            and (path.parent / "expected_output.json").is_file()
        ),
        key=lambda path: path.relative_to(EVIDENCE_ROOT).as_posix(),
    )


def read_source_url(scenario_dir: Path) -> str:
    source_path = scenario_dir / "source_url.txt"
    url = source_path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {source_path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError("Expected an HTTPS source URL")

    if parsed.hostname not in {"www.zillow.com", "zillow.com"}:
        raise ValueError(f"Unexpected Zillow host: {parsed.hostname}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route: {parsed.path!r}; "
            f"expected {EXPECTED_ROUTE!r}"
        )

    query = parse_qs(parsed.query, keep_blank_values=True)

    if len(query.get("searchQueryState", [])) != 1:
        raise ValueError(
            "Expected exactly one searchQueryState parameter"
        )

    return url


def read_expected_output(scenario_dir: Path) -> dict:
    expected_path = scenario_dir / "expected_output.json"

    expected = json.loads(
        expected_path.read_text(encoding="utf-8")
    )

    if not isinstance(expected, dict):
        raise ValueError("Expected output must be a JSON object")

    if not expected:
        raise ValueError("Expected output cannot be empty")

    if not set(expected).issubset(VIEW_KEYS):
        raise ValueError(
            f"Expected output contains unknown view keys: "
            f"{set(expected) - VIEW_KEYS}"
        )

    for key, state in expected.items():
        if not isinstance(state, dict):
            raise ValueError(f"{key} must be a JSON object")

        if set(state) != {"value"}:
            raise ValueError(
                f"{key} must contain only the value field"
            )

        if type(state["value"]) is not bool or state["value"] is not True:
            raise ValueError(f"{key}.value must be Boolean true")

    return expected


def extract_view_state(url: str) -> dict:
    search_state = extract_search_query_state(url)

    filter_state = search_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object")

    return {
        key: filter_state[key]
        for key in VIEW_KEYS
        if key in filter_state
    }


def build_actual_output(
    scenario_dir: Path,
    url: str,
) -> dict:
    expected = read_expected_output(scenario_dir)
    actual = extract_view_state(url)

    if actual != expected:
        raise ValueError(
            "Extracted view state does not match expected output.\n"
            f"Expected: {json.dumps(expected, sort_keys=True)}\n"
            f"Actual:   {json.dumps(actual, sort_keys=True)}"
        )

    return actual


def write_json_atomic(output_path: Path, data: dict) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{output_path.name}.",
        suffix=".tmp",
        dir=output_path.parent,
    )

    try:
        with os.fdopen(
            file_descriptor,
            "w",
            encoding="utf-8",
            newline="\n",
        ) as output_file:
            json.dump(data, output_file, indent=2, sort_keys=True)
            output_file.write("\n")

        os.replace(temporary_name, output_path)

    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate actual fixtures for Sold Views evidence."
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual output fixtures.",
    )

    args = parser.parse_args()

    scenarios = discover_scenarios()

    generated = 0
    skipped = 0
    failed = 0

    for scenario_dir in scenarios:
        scenario_name = scenario_dir.relative_to(
            EVIDENCE_ROOT
        ).as_posix()

        output_path = (
            scenario_dir / "fixture" / "actual_output.json"
        )

        try:
            if (
                output_path.is_file()
                and output_path.stat().st_size > 0
                and not args.overwrite
            ):
                print(
                    f"SKIP: {scenario_name} "
                    "(actual output already exists)"
                )
                skipped += 1
                continue

            url = read_source_url(scenario_dir)

            actual_output = build_actual_output(
                scenario_dir,
                url,
            )

            write_json_atomic(output_path, actual_output)

            print(f"GENERATED: {scenario_name}")
            generated += 1

        except Exception as exc:
            print(f"FAILED: {scenario_name}: {exc}")
            failed += 1

    print("\nSummary")
    print(f"Scenarios: {len(scenarios)}")
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
