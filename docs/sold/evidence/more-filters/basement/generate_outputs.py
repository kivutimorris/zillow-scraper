from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


# ---------------------------------------------------------------------
# Project paths and shared adapter
# ---------------------------------------------------------------------

EVIDENCE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = Path(__file__).resolve().parents[5]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from conftest import (  # noqa: E402
    BASEMENT_KEYS,
    EXPECTED_ROUTE,
    SCENARIOS,
)

from filter.functions.url_state_adapter import (  # noqa: E402
    extract_search_query_state,
)


# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------

ZILLOW_HOSTS = {
    "www.zillow.com",
    "zillow.com",
}

OUTPUT_FILENAME = "actual_output.json"


# ---------------------------------------------------------------------
# URL validation
# ---------------------------------------------------------------------

def validate_source_url(url: str, scenario_name: str) -> None:
    """Validate the source URL before extracting its state."""

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(
            f"{scenario_name}: source URL must use HTTPS."
        )

    if parsed.netloc.lower() not in ZILLOW_HOSTS:
        raise ValueError(
            f"{scenario_name}: source URL is not hosted by Zillow."
        )

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario_name}: unexpected route "
            f"{parsed.path!r}; expected {EXPECTED_ROUTE!r}."
        )

    query_parameters = parse_qs(
        parsed.query,
        keep_blank_values=True,
    )

    search_states = query_parameters.get("searchQueryState", [])

    if len(search_states) != 1:
        raise ValueError(
            f"{scenario_name}: expected exactly one "
            "searchQueryState query parameter."
        )


# ---------------------------------------------------------------------
# Basement-state extraction
# ---------------------------------------------------------------------

def extract_basement_state(
    url: str,
    scenario_name: str,
) -> dict:
    """
    Extract only basement-related filter keys.

    Omitted keys remain omitted. Values retain their original
    JSON types.
    """

    search_state = extract_search_query_state(url)

    if not isinstance(search_state, dict):
        raise ValueError(
            f"{scenario_name}: extracted search state is not a dictionary."
        )

    filter_state = search_state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError(
            f"{scenario_name}: searchQueryState has no valid filterState."
        )

    return {
        key: filter_state[key]
        for key in BASEMENT_KEYS
        if key in filter_state
    }


# ---------------------------------------------------------------------
# Scenario processing
# ---------------------------------------------------------------------

def process_scenario(
    scenario_name: str,
    expected_basement_state: dict,
    overwrite: bool = False,
) -> str:
    """Generate one scenario's actual output."""

    scenario_dir = EVIDENCE_ROOT / scenario_name

    source_file = scenario_dir / "source_url.txt"
    fixture_dir = scenario_dir / "fixture"
    output_file = fixture_dir / OUTPUT_FILENAME

    if not source_file.is_file():
        raise FileNotFoundError(
            f"{scenario_name}: missing source_url.txt."
        )

    url = source_file.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(
            f"{scenario_name}: source_url.txt is empty."
        )

    validate_source_url(url, scenario_name)

    actual_basement_state = extract_basement_state(
        url,
        scenario_name,
    )

    # Prevent a source URL from being silently assigned to
    # the wrong scenario.
    if actual_basement_state != expected_basement_state:
        raise ValueError(
            f"{scenario_name}: basement URL state does not match "
            "the independent scenario manifest.\n"
            f"Expected: {json.dumps(expected_basement_state, sort_keys=True)}\n"
            f"Actual:   {json.dumps(actual_basement_state, sort_keys=True)}"
        )

    output_data = {
        "route": EXPECTED_ROUTE,
        "basement": actual_basement_state,
    }

    # Preserve existing populated evidence unless overwrite
    # has explicitly been requested.
    if output_file.is_file() and output_file.stat().st_size > 0:
        if not overwrite:
            return "SKIPPED (existing output preserved)"

    fixture_dir.mkdir(parents=True, exist_ok=True)

    serialized = json.dumps(
        output_data,
        indent=4,
        ensure_ascii=False,
    ) + "\n"

    # Write to a temporary file before replacing the destination.
    temporary_file = output_file.with_suffix(".json.tmp")

    try:
        temporary_file.write_text(
            serialized,
            encoding="utf-8",
        )
        temporary_file.replace(output_file)
    finally:
        if temporary_file.exists():
            temporary_file.unlink()

    return "GENERATED"


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Generate actual URL-state outputs for "
            "G9 Sold Basement evidence."
        )
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual_output.json files.",
    )

    args = parser.parse_args()

    print("=" * 72)
    print("G9 SOLD MORE FILTERS - BASEMENT")
    print("Actual Output Generator")
    print("=" * 72)

    generated = 0
    skipped = 0
    failed = 0

    for scenario_name, expected_state in SCENARIOS.items():
        print(f"\n[{scenario_name}]")

        try:
            result = process_scenario(
                scenario_name=scenario_name,
                expected_basement_state=expected_state,
                overwrite=args.overwrite,
            )

            print(f"  {result}")

            if result == "GENERATED":
                generated += 1
            else:
                skipped += 1

        except Exception as exc:
            print(f"  FAILED: {exc}")
            failed += 1

    print("\n" + "=" * 72)
    print("GENERATION SUMMARY")
    print("=" * 72)
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")
    print(f"Total:     {len(SCENARIOS)}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
