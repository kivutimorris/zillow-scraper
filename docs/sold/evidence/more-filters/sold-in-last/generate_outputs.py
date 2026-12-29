import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"
FILTER_KEY = "doz"

SCENARIOS = (
    "any",
    "1-day",
    "7-days",
    "14-days",
    "30-days",
    "90-days",
    "6-months",
    "12-months",
    "24-months",
    "36-months",
)

ALLOWED_VALUES = {
    "1", "7", "14", "30", "90",
    "6m", "12m", "24m", "36m",
}

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


def read_source_url(path: Path) -> str:
    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"Expected HTTPS URL: {path}")

    if parsed.hostname != "www.zillow.com":
        raise ValueError(f"Unexpected host in {path}: {parsed.hostname}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(f"Unexpected route in {path}: {parsed.path}")

    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    matches = [value for key, value in pairs if key == "searchQueryState"]

    if len(matches) != 1:
        raise ValueError(
            f"{path}: expected exactly one searchQueryState; "
            f"found {len(matches)}."
        )

    return url


def build_actual_output(url: str, scenario: str) -> dict:
    search_state = extract_search_query_state(url)
    filter_state = search_state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError("searchQueryState.filterState must be an object.")

    actual_filter = {}

    if FILTER_KEY in filter_state:
        selected = filter_state[FILTER_KEY]

        if not isinstance(selected, dict):
            raise ValueError(f"{FILTER_KEY} must be an object.")

        value = selected.get("value")

        if type(value) is not str or value not in ALLOWED_VALUES:
            raise ValueError(
                f"Unexpected {FILTER_KEY} value in {scenario}: {selected!r}"
            )

        if set(selected) != {"value"}:
            raise ValueError(
                f"Unexpected fields inside {FILTER_KEY} in {scenario}: "
                f"{selected!r}"
            )

        actual_filter[FILTER_KEY] = {"value": value}

    elif scenario != "any":
        raise ValueError(
            f"Missing {FILTER_KEY} in selected scenario: {scenario}"
        )

    return {
        "route": urlsplit(url).path,
        "filter_state": actual_filter,
    }


def write_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2)
            file.write("\n")

        os.replace(temp_name, path)

    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Sold in Last actual outputs using the shared URL adapter."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing populated actual outputs.",
    )
    args = parser.parse_args()

    created = 0
    skipped = 0

    try:
        for scenario in SCENARIOS:
            folder = EVIDENCE_ROOT / scenario
            source_path = folder / "source_url.txt"
            output_path = folder / "fixture" / "actual_output.json"

            if not source_path.is_file():
                raise FileNotFoundError(f"Missing source URL: {source_path}")

            if output_path.exists() and not args.overwrite:
                if output_path.read_text(encoding="utf-8-sig").strip():
                    print(f"SKIPPED existing output: {output_path}")
                    skipped += 1
                    continue

            url = read_source_url(source_path)
            actual = build_actual_output(url, scenario)
            write_json_atomic(output_path, actual)

            print(f"GENERATED: {output_path}")
            created += 1

        print(f"\nSummary: {created} generated, {skipped} skipped.")
        return 0

    except Exception as exc:
        print(f"FAILED: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
