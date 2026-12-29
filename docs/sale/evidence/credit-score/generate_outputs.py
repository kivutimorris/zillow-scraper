import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "no-selection": None,
    "579-or-below": "CS579_AND_BELOW",
    "580-619": "CS580_619",
    "620-659": "CS620_659",
    "660-719": "CS660_719",
    "720-and-above": "CS720_AND_ABOVE",
}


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

    for scenario, expected_value in SCENARIOS.items():
        scenario_dir = EVIDENCE_DIR / scenario
        source_path = scenario_dir / "source_url.txt"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        if not source_path.is_file():
            print(f"ERROR {scenario}: source_url.txt is missing")
            failures += 1
            continue

        url = source_path.read_text(encoding="utf-8").strip()

        try:
            parts = urlsplit(url)
            state = extract_search_query_state(url)
        except Exception as exc:
            print(f"ERROR {scenario}: cannot parse source URL: {exc}")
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
        if not isinstance(filter_state, dict):
            print(f"ERROR {scenario}: filterState is not an object")
            failures += 1
            continue

        captured_value = filter_state.get("mccs")

        if expected_value is None:
            if "mccs" in filter_state:
                print(f"ERROR {scenario}: expected mccs to be absent")
                failures += 1
                continue

            output_filter_state = {}

        else:
            if not isinstance(captured_value, dict):
                print(f"ERROR {scenario}: captured mccs state is missing")
                failures += 1
                continue

            if captured_value.get("value") != expected_value:
                print(
                    f"ERROR {scenario}: expected mccs value "
                    f"{expected_value!r}, got {captured_value.get('value')!r}"
                )
                failures += 1
                continue

            output_filter_state = {
                "mccs": captured_value,
            }

        output = {
            "route": parts.path,
            "filter_state": output_filter_state,
        }

        try:
            result = write_json(actual_path, output, args.overwrite)
            print(f"{result}: {scenario}/fixture/actual_output.json")
        except OSError as exc:
            print(f"ERROR {scenario}: could not write actual output: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())