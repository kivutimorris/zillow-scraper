import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse


ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

VALUES = (
    500, 750, 1000, 1250, 1500,
    1750, 2000, 2250, 2500, 2750,
    3000, 3500, 4000, 5000, 7500,
)

SCENARIOS = {
    **{f"min-only/{value}": {"min": value} for value in VALUES},
    "min-only/no-min": None,
    **{f"max-only/{value}": {"max": value} for value in VALUES},
    "max-only/no-max": None,
    "min-and-max": {"max": 7500, "min": 500},
}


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

    if parsed.scheme != "https":
        raise ValueError(f"Unexpected URL scheme: {parsed.scheme}")

    if parsed.netloc.lower() not in {"www.zillow.com", "zillow.com"}:
        raise ValueError(f"Unexpected Zillow host: {parsed.netloc}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route: {parsed.path}; expected {EXPECTED_ROUTE}"
        )

    query = parse_qs(parsed.query, keep_blank_values=True)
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
    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError(f"{name}: filterState is missing or invalid")

    expected_sqft = SCENARIOS[name]
    actual_sqft = filter_state.get("sqft")

    if expected_sqft is None:
        if "sqft" in filter_state:
            raise ValueError(
                f"{name}: sqft should be omitted, got {actual_sqft!r}"
            )
    elif actual_sqft != expected_sqft:
        raise ValueError(
            f"{name}: expected sqft={expected_sqft}, "
            f"got {actual_sqft!r}"
        )


def main() -> None:
    created = 0

    for name, _ in SCENARIOS.items():
        scenario_dir = ROOT / name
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

        print(f"Created: {output_path.relative_to(ROOT)}")
        created += 1

    print(f"\nValidated and created {created} expected outputs.")


if __name__ == "__main__":
    main()