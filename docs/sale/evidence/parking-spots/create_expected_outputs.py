import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

EVIDENCE_DIR = Path(__file__).resolve().parent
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


def read_source_state(source):
    url = source.read_text(encoding="utf-8").strip()
    parts = urlsplit(url)

    if (
        parts.scheme != "https"
        or parts.netloc.lower() not in {"www.zillow.com", "zillow.com"}
    ):
        raise ValueError("Invalid Zillow URL")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(f"Unexpected route: {parts.path!r}")

    query = parse_qs(parts.query, keep_blank_values=True)
    values = query.get("searchQueryState", [])

    if len(values) != 1:
        raise ValueError("Expected exactly one searchQueryState parameter")

    state = json.loads(values[0])

    if not isinstance(state, dict):
        raise ValueError("searchQueryState must be a JSON object")

    return parts.path, state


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
        target = EVIDENCE_DIR / scenario / "expected_output.json"

        if not source.is_file():
            print(f"ERROR {scenario}: source_url.txt missing")
            failures += 1
            continue

        try:
            route, state = read_source_state(source)
            validate_parking_state(state, expected_min)

            output = {
                "route": route,
                "search_query_state": state,
            }

            result = write_json(target, output, args.overwrite)
            print(f"{result}: {scenario}/expected_output.json")

        except Exception as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())