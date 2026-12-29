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
FILTER_KEY = "onlyPriceReduction"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


def read_source_url(path: Path) -> str:
    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError("Source URL is empty.")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError("Expected HTTPS URL.")

    if parsed.hostname != "www.zillow.com":
        raise ValueError(f"Unexpected host: {parsed.hostname}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(f"Unexpected route: {parsed.path}")

    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    matches = [value for key, value in pairs if key == "searchQueryState"]

    if len(matches) != 1:
        raise ValueError(
            f"Expected exactly one searchQueryState; found {len(matches)}."
        )

    return url


def build_actual_output(url: str) -> dict:
    search_state = extract_search_query_state(url)
    filter_state = search_state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError("searchQueryState.filterState must be an object.")

    if FILTER_KEY not in filter_state:
        raise ValueError(f"Missing filter key: {FILTER_KEY}")

    selected_state = filter_state[FILTER_KEY]

    if selected_state != {"value": True}:
        raise ValueError(
            f"{FILTER_KEY} must be exactly {{'value': True}}; "
            f"received {selected_state!r}"
        )

    return {
        "route": urlsplit(url).path,
        "filter_state": {
            FILTER_KEY: selected_state,
        },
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
        description="Generate Sold Price Reduction actual output."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing populated actual output.",
    )
    args = parser.parse_args()

    source_path = EVIDENCE_ROOT / "source_url.txt"
    output_path = EVIDENCE_ROOT / "fixture" / "actual_output.json"

    try:
        if not source_path.is_file():
            raise FileNotFoundError(f"Missing source URL: {source_path}")

        if output_path.exists() and not args.overwrite:
            if output_path.read_text(encoding="utf-8").strip():
                print(f"SKIPPED existing output: {output_path}")
                return 0

        url = read_source_url(source_path)
        actual = build_actual_output(url)
        write_json_atomic(output_path, actual)

        print(f"GENERATED: {output_path}")
        return 0

    except Exception as exc:
        print(f"FAILED: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
