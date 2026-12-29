import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from filter.functions.url_state_adapter import extract_search_query_state

SCENARIOS = (
    "active",
    "coming-soon",
    "accepting-backup-offers",
    "pending-and-under-contract",
    "zillow-preview",
)

EXPECTED_ROUTE = "/homes/for_sale/"

FILTER_KEYS = (
    "lszp",
    "lscmsn",
    "lsact",
    "abo",
    "pnd",
)


def read_source_url(group: str) -> str:
    source_path = Path(group) / "source_url.txt"

    if not source_path.is_file():
        raise FileNotFoundError(f"Missing source URL: {source_path}")

    url = source_path.read_text(encoding="utf-8").strip()
    parsed = urlsplit(url)

    if parsed.scheme != "https" or not (
        parsed.hostname == "zillow.com"
        or (parsed.hostname or "").endswith(".zillow.com")
    ):
        raise ValueError(f"{group}: source must be an HTTPS Zillow URL")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{group}: expected route {EXPECTED_ROUTE}, got {parsed.path}"
        )

    return url


def write_json(path: Path, data: dict, overwrite: bool) -> str:
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")

    temporary_path.write_text(
        json.dumps(data, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(path)
    return "CREATED"


def generate_group(group: str, overwrite: bool) -> str:
    url = read_source_url(group)
    adapter_output = extract_search_query_state(url)

    if not isinstance(adapter_output, dict):
        raise TypeError(
            f"{group}: adapter output must be a dictionary"
        )

    raw_filter_state = adapter_output.get("filterState")

    if not isinstance(raw_filter_state, dict):
        raise ValueError(
            f"{group}: adapter output has no dictionary filterState"
        )

    # Keep only the listing-status keys being tested.
    # Preserve nested values and omit keys absent from the adapter output.
    filter_state = {
        key: raw_filter_state[key]
        for key in FILTER_KEYS
        if key in raw_filter_state
    }

    output = {
        "route": urlsplit(url).path,
        "filter_state": filter_state,
    }

    output_path = Path(group) / "fixture" / "actual_output.json"
    return write_json(output_path, output, overwrite)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual_output.json files",
    )
    args = parser.parse_args()

    failures = 0

    for group in SCENARIOS:
        try:
            result = generate_group(group, args.overwrite)
            print(f"{group}: {result}")

        except Exception as exc:
            failures += 1
            print(f"{group}: FAILED - {exc}")

    print(f"\nScenarios: {len(SCENARIOS)} | Failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())