from pathlib import Path
from urllib.parse import urlsplit
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[3]
EXPECTED_ROUTE = "/homes/for_sale/"

SCENARIOS = {
    "max-only": {"max": 2023},
    "min-only": {"min": 2003},
    "min-and-max": {"min": 2003, "max": 2023},
}

sys.path.insert(0, str(REPOSITORY_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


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


def write_json(path, data, overwrite=False):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        print(f"SKIPPED (already populated): {path.relative_to(ROOT)}")
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"CREATED: {path.relative_to(ROOT)}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate Year Built actual outputs using the shared adapter."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing actual output files.",
    )
    args = parser.parse_args()

    errors = []

    for folder, expected_built in SCENARIOS.items():
        try:
            url, parts = read_source_url(folder)
            state = extract_search_query_state(url)

            if not isinstance(state, dict):
                raise ValueError("Adapter did not return a JSON object.")

            actual_built = state.get("filterState", {}).get("built")
            if actual_built != expected_built:
                raise ValueError(
                    f"{folder}: Adapter built state is {actual_built!r}; "
                    f"expected {expected_built!r}."
                )

            output = {
                "route": parts.path,
                "search_query_state": state,
            }

            write_json(
                ROOT / folder / "fixture" / "actual_output.json",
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