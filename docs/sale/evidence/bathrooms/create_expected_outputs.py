import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "any": None,
    "1-plus": 1,
    "1.5-plus": 1.5,
    "2-plus": 2,
    "3-plus": 3,
    "4-plus": 4,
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
        help="Replace existing populated expected outputs.",
    )
    args = parser.parse_args()

    failures = 0

    for scenario, expected_minimum in SCENARIOS.items():
        scenario_dir = EVIDENCE_DIR / scenario
        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"

        if not source_path.is_file():
            print(f"ERROR {scenario}: source_url.txt is missing")
            failures += 1
            continue

        url = source_path.read_text(encoding="utf-8").strip()

        try:
            parts = urlsplit(url)
            query = parse_qs(parts.query, keep_blank_values=True)

            values = query.get("searchQueryState", [])
            if len(values) != 1:
                raise ValueError(
                    "expected exactly one searchQueryState parameter"
                )

            search_state = json.loads(values[0])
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

        filter_state = search_state.get("filterState", {})
        if not isinstance(filter_state, dict):
            print(f"ERROR {scenario}: filterState is not an object")
            failures += 1
            continue

        if expected_minimum is None:
            if "baths" in filter_state:
                print(f"ERROR {scenario}: expected baths to be absent")
                failures += 1
                continue

            output_filter_state = {}
        else:
            expected_baths = {"min": expected_minimum}
            captured_baths = filter_state.get("baths")

            if captured_baths != expected_baths:
                print(
                    f"ERROR {scenario}: expected baths "
                    f"{expected_baths!r}, got {captured_baths!r}"
                )
                failures += 1
                continue

            actual_minimum = captured_baths.get("min")
            if type(actual_minimum) not in (int, float):
                print(f"ERROR {scenario}: baths minimum is not numeric")
                failures += 1
                continue

            output_filter_state = {"baths": captured_baths}

        output = {
            "route": parts.path,
            "filter_state": output_filter_state,
        }

        try:
            result = write_json(expected_path, output, args.overwrite)
            print(f"{result}: {scenario}/expected_output.json")
        except OSError as exc:
            print(f"ERROR {scenario}: could not write expected output: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
