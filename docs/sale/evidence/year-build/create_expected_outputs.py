from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "max-only": {"max": 2023},
    "min-only": {"min": 2003},
    "min-and-max": {"min": 2003, "max": 2023},
}


def read_source_url(folder):
    source_file = ROOT / folder / "source_url.txt"

    if not source_file.is_file():
        raise FileNotFoundError(f"Missing source URL: {source_file}")

    url = source_file.read_text(encoding="utf-8").strip()
    parts = urlsplit(url)

    if parts.scheme != "https":
        raise ValueError(f"{folder}: Source URL must use HTTPS.")

    if not parts.hostname or not (
        parts.hostname == "zillow.com"
        or parts.hostname.endswith(".zillow.com")
    ):
        raise ValueError(f"{folder}: Source URL is not a Zillow URL.")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{folder}: Expected route {EXPECTED_ROUTE}, got {parts.path}"
        )

    return url, parts


def extract_source_state(url, folder):
    parts = urlsplit(url)
    query = parse_qs(parts.query, keep_blank_values=True)
    values = query.get("searchQueryState", [])

    if len(values) != 1:
        raise ValueError(
            f"{folder}: Expected exactly one searchQueryState parameter."
        )

    try:
        state = json.loads(values[0])
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{folder}: Invalid searchQueryState JSON: {exc}"
        ) from exc

    if not isinstance(state, dict):
        raise ValueError(f"{folder}: searchQueryState must be a JSON object.")

    return state


def write_json(path, data, overwrite=False):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        print(f"SKIPPED (already populated): {path.relative_to(ROOT)}")
        return False

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"CREATED: {path.relative_to(ROOT)}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Create Year Built expected outputs from source URLs."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing expected output files.",
    )
    args = parser.parse_args()

    errors = []

    for folder, expected_built in SCENARIOS.items():
        try:
            url, parts = read_source_url(folder)
            state = extract_source_state(url, folder)

            filter_state = state.get("filterState", {})
            actual_built = filter_state.get("built")

            if actual_built != expected_built:
                raise ValueError(
                    f"{folder}: Source built state is {actual_built!r}; "
                    f"expected {expected_built!r}."
                )

            output = {
                "route": parts.path,
                "search_query_state": state,
            }

            write_json(
                ROOT / folder / "expected_output.json",
                output,
                args.overwrite,
            )

        except Exception as exc:
            errors.append(f"{folder}: {exc}")
            print(f"ERROR: {folder}: {exc}")

    print(f"\nScenarios: {len(SCENARIOS)}")
    print(f"Errors: {len(errors)}")

    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()