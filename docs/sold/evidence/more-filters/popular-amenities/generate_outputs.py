import argparse
import json
import os
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from conftest import (
    EVIDENCE_ID,
    EXPECTED_ROUTE,
    EVIDENCE_ROOT,
    POPULAR_AMENITIES_KEYS,
    SCENARIOS,
    PROJECT_ROOT,
)

from filter.functions.url_state_adapter import extract_search_query_state


def write_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2, sort_keys=True)
            file.write("\n")

        os.replace(temp_name, path)

    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def read_source_url(path: Path) -> str:
    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"Expected HTTPS URL: {path}")

    if parsed.hostname != "www.zillow.com":
        raise ValueError(f"Unexpected URL host: {parsed.hostname}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route in {path}: {parsed.path}"
        )

    query_values = parse_qs(parsed.query).get("searchQueryState", [])

    if len(query_values) != 1:
        raise ValueError(
            f"Expected exactly one searchQueryState in {path}"
        )

    return url


def extract_popular_amenities(url: str) -> dict:
    search_state = extract_search_query_state(url)

    if not isinstance(search_state, dict):
        raise ValueError("Adapter did not return a dictionary.")

    filter_state = search_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError("searchQueryState.filterState is not a dictionary.")

    return {
        key: filter_state[key]
        for key in POPULAR_AMENITIES_KEYS
        if key in filter_state
    }


def validate_amenity_state(
    scenario_name: str,
    actual: dict,
) -> None:
    expected = SCENARIOS[scenario_name]

    if actual != expected:
        raise ValueError(
            f"{scenario_name}: URL state does not match manifest.\n"
            f"Expected: {expected}\n"
            f"Actual:   {actual}"
        )

    for key, state in actual.items():
        if not isinstance(state, dict):
            raise ValueError(
                f"{scenario_name}: {key} state must be a dictionary."
            )

        if set(state) != {"value"}:
            raise ValueError(
                f"{scenario_name}: unexpected structure for {key}: {state}"
            )

        if type(state["value"]) is not bool or state["value"] is not True:
            raise ValueError(
                f"{scenario_name}: {key}.value must be Boolean true."
            )


def build_actual_output(
    scenario_name: str,
    url: str,
) -> dict:
    actual_amenities = extract_popular_amenities(url)

    validate_amenity_state(
        scenario_name,
        actual_amenities,
    )

    return {
        "evidence_id": EVIDENCE_ID,
        "scenario": scenario_name,
        "route": urlsplit(url).path,
        "popular_amenities": actual_amenities,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Generate actual outputs for Popular Amenities "
            "URL-state evidence."
        )
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing populated actual output files.",
    )
    args = parser.parse_args()

    generated = 0
    skipped = 0
    failed = 0

    for scenario_name in sorted(SCENARIOS):
        scenario_dir = EVIDENCE_ROOT / scenario_name
        source_path = scenario_dir / "source_url.txt"
        output_path = (
            scenario_dir
            / "fixture"
            / "actual_output.json"
        )

        try:
            if not source_path.is_file():
                raise FileNotFoundError(
                    f"Missing source URL: {source_path}"
                )

            if output_path.exists() and not args.overwrite:
                existing = output_path.read_text(
                    encoding="utf-8"
                ).strip()

                if existing:
                    print(f"SKIP existing: {scenario_name}")
                    skipped += 1
                    continue

            url = read_source_url(source_path)
            actual = build_actual_output(scenario_name, url)

            write_json_atomic(output_path, actual)

            print(f"GENERATED: {scenario_name}")
            generated += 1

        except Exception as exc:
            print(f"FAILED: {scenario_name}")
            print(f"  {exc}")
            failed += 1

    print()
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")
    print(f"Total:     {len(SCENARIOS)}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
