import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse


SCENARIOS = {
    "any": None,
    "1-plus": 1,
    "2-plus": 2,
    "3-plus": 3,
    "4-plus": 4,
}

EXPECTED_ROUTE = "/homes/for_sale/"


def load_source_url(scenario_dir: Path) -> str:
    path = scenario_dir / "source_url.txt"

    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    url = path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(f"Empty source URL: {path}")

    return url


def extract_state_from_source(url: str) -> dict:
    parsed = urlparse(url)

    if parsed.netloc.lower() not in {
        "www.zillow.com",
        "zillow.com",
    }:
        raise ValueError(f"Unexpected Zillow host: {parsed.netloc}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route: {parsed.path}; "
            f"expected {EXPECTED_ROUTE}"
        )

    query = parse_qs(
        parsed.query,
        keep_blank_values=True,
    )

    values = query.get("searchQueryState", [])

    if len(values) != 1:
        raise ValueError(
            "Expected exactly one searchQueryState parameter"
        )

    state = json.loads(values[0])

    if not isinstance(state, dict):
        raise ValueError("searchQueryState must be a JSON object")

    return state


def validate_scenario(name: str, state: dict) -> None:
    expected_parks = SCENARIOS[name]

    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError(f"{name}: filterState is missing or invalid")

    expected_gar = {"value": True}
    actual_gar = filter_state.get("gar")

    if actual_gar != expected_gar:
        raise ValueError(
            f"{name}: expected gar={expected_gar}, "
            f"got {actual_gar!r}"
        )

    actual_parks = filter_state.get("parks")

    if expected_parks is None:
        if "parks" in filter_state:
            raise ValueError(
                f"{name}: parks should be omitted, "
                f"got {actual_parks!r}"
            )
    else:
        expected_value = {"min": expected_parks}

        if actual_parks != expected_value:
            raise ValueError(
                f"{name}: expected parks={expected_value}, "
                f"got {actual_parks!r}"
            )


def main() -> None:
    root = Path(__file__).resolve().parent

    for name in SCENARIOS:
        scenario_dir = root / name
        output_path = scenario_dir / "expected_output.json"

        if output_path.exists():
            raise FileExistsError(
                f"Refusing to overwrite existing file: {output_path}"
            )

        url = load_source_url(scenario_dir)
        state = extract_state_from_source(url)
        validate_scenario(name, state)

        output = {
            "route": EXPECTED_ROUTE,
            "search_query_state": state,
        }

        output_path.write_text(
            json.dumps(output, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        print(f"Created: {output_path.relative_to(root)}")

    print(f"\nValidated and created {len(SCENARIOS)} expected outputs.")


if __name__ == "__main__":
    main()