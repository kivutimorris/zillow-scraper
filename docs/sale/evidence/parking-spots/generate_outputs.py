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
    "any": None,
    "1-plus": 1,
    "2-plus": 2,
    "3-plus": 3,
    "4-plus": 4,
}


def write_json(path, data, overwrite):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")

    try:
        temporary.write_text(
            json.dumps(data, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()

    return "CREATED"


def validate_parking_state(state, expected_min):
    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object")

    if expected_min is None:
        if "parks" in filter_state:
            raise ValueError(
                f"Expected parks to be omitted, got {filter_state['parks']!r}"
            )
    else:
        expected = {"min": expected_min}
        actual = filter_state.get("parks")

        if actual != expected:
            raise ValueError(
                f"Expected parks={expected!r}, got {actual!r}"
            )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    failures = 0

    for scenario, expected_min in SCENARIOS.items():
        source = EVIDENCE_DIR / scenario / "source_url.txt"
        target = (
            EVIDENCE_DIR
            / scenario
            / "fixture"
            / "actual_output.json"
        )

        if not source.is_file():
            print(f"ERROR {scenario}: source_url.txt missing")
            failures += 1
            continue

        try:
            url = source.read_text(encoding="utf-8").strip()
            parts = urlsplit(url)

            if (
                parts.scheme != "https"
                or parts.netloc.lower()
                not in {"www.zillow.com", "zillow.com"}
            ):
                raise ValueError("Invalid Zillow URL")

            if parts.path != EXPECTED_ROUTE:
                raise ValueError(f"Unexpected route: {parts.path!r}")

            # Actual extraction must use the shared adapter.
            state = extract_search_query_state(url)

            validate_parking_state(state, expected_min)

            output = {
                "route": parts.path,
                "search_query_state": state,
            }

            result = write_json(target, output, args.overwrite)
            print(
                f"{result}: "
                f"{scenario}/fixture/actual_output.json"
            )

        except Exception as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())