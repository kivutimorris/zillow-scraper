from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[3]

if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/for_sale/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

VIEW_KEYS = {"cityv", "mouv", "parkv", "watv"}

SCENARIOS = {
    "city": {"cityv"},
    "mountain": {"mouv"},
    "park": {"parkv"},
    "water": {"watv"},
    "combinations/city+mountain": {"cityv", "mouv"},
    "combinations/city+park": {"cityv", "parkv"},
    "combinations/city+water": {"cityv", "watv"},
    "combinations/mountain+park": {"mouv", "parkv"},
    "combinations/mountain+water": {"mouv", "watv"},
    "combinations/park+water": {"parkv", "watv"},
    "combinations/city+mountain+park": {"cityv", "mouv", "parkv"},
    "combinations/city+mountain+water": {"cityv", "mouv", "watv"},
    "combinations/city+park+water": {"cityv", "parkv", "watv"},
    "combinations/mountain+park+water": {"mouv", "parkv", "watv"},
    "combinations/city+mountain+park+water": {
        "cityv", "mouv", "parkv", "watv"
    },
}


def validate_source_url(source_path: Path):
    if not source_path.is_file():
        raise FileNotFoundError(f"Missing source URL: {source_path}")

    url = source_path.read_text(encoding="utf-8").strip()
    if not url:
        raise ValueError(f"Empty source URL: {source_path}")

    parsed = urlsplit(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Invalid URL scheme: {source_path}")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected Zillow host: {source_path}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Expected route {EXPECTED_ROUTE!r}, got {parsed.path!r}: "
            f"{source_path}"
        )

    params = parse_qs(parsed.query, keep_blank_values=True)
    if len(params.get("searchQueryState", [])) != 1:
        raise ValueError(
            f"Expected exactly one searchQueryState parameter: {source_path}"
        )

    return url


def validate_view_state(state: dict, selected_keys: set[str], scenario: str):
    if not isinstance(state, dict):
        raise ValueError(f"{scenario}: adapter did not return a dictionary")

    filter_state = state.get("filterState")
    if not isinstance(filter_state, dict):
        raise ValueError(f"{scenario}: filterState is missing or invalid")

    for key in VIEW_KEYS:
        if key in selected_keys:
            if filter_state.get(key) != {"value": True}:
                raise ValueError(
                    f"{scenario}: expected {key}={{'value': True}}, "
                    f"got {filter_state.get(key)!r}"
                )
        elif key in filter_state:
            raise ValueError(
                f"{scenario}: unselected key {key} should be omitted"
            )


def write_json(path: Path, data: dict, overwrite: bool):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        raise FileExistsError(
            f"Refusing to overwrite existing file: {path}\n"
            "Use --overwrite only when replacement is intentional."
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser(
        description="Generate actual adapter outputs for Sale Views evidence."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing existing fixture/actual_output.json files.",
    )
    args = parser.parse_args()

    failures = []

    for relative_path, selected_keys in SCENARIOS.items():
        scenario_dir = ROOT / relative_path
        source_path = scenario_dir / "source_url.txt"
        output_path = scenario_dir / "fixture" / "actual_output.json"

        try:
            source_url = validate_source_url(source_path)
            actual_state = extract_search_query_state(source_url)

            validate_view_state(actual_state, selected_keys, relative_path)
            write_json(output_path, actual_state, args.overwrite)

            print(f"CREATED: {output_path.relative_to(ROOT)}")
        except Exception as exc:
            failures.append((relative_path, exc))
            print(f"FAILED:  {relative_path}: {exc}")

    print(f"\nScenarios processed: {len(SCENARIOS)}")
    print(f"Failures: {len(failures)}")

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()