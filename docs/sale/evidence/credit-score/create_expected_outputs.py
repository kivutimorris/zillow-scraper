from pathlib import Path
from urllib.parse import urlparse, parse_qs
import argparse
import json


EVIDENCE_DIR = Path(__file__).resolve().parent

EXPECTED = {
    "no-selection": None,
    "579-or-below": "CS579_AND_BELOW",
    "580-619": "CS580_619",
    "620-659": "CS620_659",
    "660-719": "CS660_719",
    "720-and-above": "CS720_AND_ABOVE",
}


def read_search_state(source_path: Path) -> tuple[str, dict]:
    url = source_path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {source_path}")

    parsed = urlparse(url)

    if parsed.scheme != "https" or parsed.netloc.lower() != "www.zillow.com":
        raise ValueError(f"Not a valid Zillow HTTPS URL: {source_path}")

    if parsed.path != "/homes/for_sale/":
        raise ValueError(f"Unexpected route {parsed.path!r}: {source_path}")

    query = parse_qs(parsed.query)
    states = query.get("searchQueryState")

    if not states or len(states) != 1:
        raise ValueError(f"Missing or duplicate searchQueryState: {source_path}")

    state = json.loads(states[0])

    if not isinstance(state, dict):
        raise ValueError(f"searchQueryState must be a JSON object: {source_path}")

    filter_state = state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError(f"filterState must be a JSON object: {source_path}")

    return parsed.path, filter_state


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing expected_output.json files.",
    )
    args = parser.parse_args()

    passed = 0

    for scenario, expected_value in EXPECTED.items():
        scenario_dir = EVIDENCE_DIR / scenario
        source_path = scenario_dir / "source_url.txt"
        output_path = scenario_dir / "expected_output.json"

        if not source_path.is_file():
            raise FileNotFoundError(f"Missing source URL: {source_path}")

        route, filter_state = read_search_state(source_path)

        actual_value = filter_state.get("mccs")

        if expected_value is None:
            if "mccs" in filter_state:
                raise ValueError(
                    f"{scenario}: expected mccs to be absent, "
                    f"but found {actual_value!r}"
                )
        else:
            expected_filter = {"value": expected_value}

            if actual_value != expected_filter:
                raise ValueError(
                    f"{scenario}: expected mccs={expected_filter!r}, "
                    f"found {actual_value!r}"
                )

        expected_filter_state = (
            {} if expected_value is None
            else {"mccs": {"value": expected_value}}
        )

        output = {
            "route": route,
            "filter_state": expected_filter_state,
        }

        if output_path.exists() and output_path.stat().st_size > 0:
            if not args.overwrite:
                raise FileExistsError(
                    f"Refusing to overwrite populated file: {output_path}. "
                    "Use --overwrite if replacement is intentional."
                )

        output_path.write_text(
            json.dumps(output, indent=2) + "\n",
            encoding="utf-8",
        )

        print(f"[OK] {scenario}: expected output created")
        passed += 1

    print(f"\nCompleted: {passed}/{len(EXPECTED)} expected outputs created.")


if __name__ == "__main__":
    main()
