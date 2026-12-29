import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


SCENARIOS = ("max-only", "min-only", "min-and-max")
EXPECTED_ROUTE = "/homes/for_sale/"


def write_json(path: Path, data: dict, overwrite: bool) -> str:
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")

    try:
        temporary.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()

    return "CREATED"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing populated actual outputs.",
    )
    args = parser.parse_args()

    failures = 0

    for scenario in SCENARIOS:
        scenario_dir = EVIDENCE_DIR / scenario
        source_path = scenario_dir / "source_url.txt"
        output_path = scenario_dir / "fixture" / "actual_output.json"

        if not source_path.is_file():
            print(f"ERROR {scenario}: source_url.txt is missing")
            failures += 1
            continue

        url = source_path.read_text(encoding="utf-8").strip()

        try:
            parts = urlsplit(url)
            state = extract_search_query_state(url)
        except Exception as exc:
            print(f"ERROR {scenario}: cannot extract URL state: {exc}")
            failures += 1
            continue

        if parts.scheme != "https" or parts.netloc.lower() not in {
            "www.zillow.com",
            "zillow.com",
        }:
            print(f"ERROR {scenario}: source is not an HTTPS Zillow URL")
            failures += 1
            continue

        if parts.path != EXPECTED_ROUTE:
            print(f"ERROR {scenario}: unexpected route {parts.path!r}")
            failures += 1
            continue

        filter_state = state.get("filterState", {})
        price_state = filter_state.get("price")

        if not isinstance(price_state, dict):
            print(f"ERROR {scenario}: filterState.price is missing or invalid")
            failures += 1
            continue

        output = {
            "route": parts.path,
            "filter_state": {
                "price": price_state,
            },
        }

        try:
            result = write_json(output_path, output, args.overwrite)
            print(f"{result}: {scenario}/fixture/actual_output.json")
        except OSError as exc:
            print(f"ERROR {scenario}: could not write actual output: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())