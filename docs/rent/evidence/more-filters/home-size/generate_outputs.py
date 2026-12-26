import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[4]

sys.path.insert(0, str(REPO_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

HOME_SIZE_KEY = "sqft"
HOME_SIZE_BOUNDS = {"min", "max"}

ALLOWED_HOSTS = {"zillow.com", "www.zillow.com"}
EXPECTED_ROUTE = "/homes/for_rent/"

def generate_output(scenario_dir: Path) -> str:
    source_file = scenario_dir / "source_url.txt"
    expected_file = scenario_dir / "expected_output.json"

    url = source_file.read_text(encoding="utf-8-sig").strip()
    parts = urlsplit(url)

    if parts.scheme != "https":
        raise ValueError("Source URL must use HTTPS")

    if parts.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected URL host: {parts.hostname}")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(
            f"Unexpected route: {parts.path!r}; expected {EXPECTED_ROUTE!r}"
        )

    state = extract_search_query_state(url)
    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object")

    if HOME_SIZE_KEY not in filter_state:
        raise ValueError("Missing 'sqft' in filterState")

    home_size_state = filter_state[HOME_SIZE_KEY]

    if not isinstance(home_size_state, dict):
        raise ValueError("'sqft' must be a JSON object")

    if not home_size_state:
        raise ValueError("'sqft' must contain at least one bound")

    unexpected_bounds = set(home_size_state) - HOME_SIZE_BOUNDS

    if unexpected_bounds:
        raise ValueError(
            f"Unexpected sqft bounds: {sorted(unexpected_bounds)}"
        )

    for bound, value in home_size_state.items():
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(
                f"sqft.{bound} must be an integer, found {value!r}"
            )

        if value <= 0:
            raise ValueError(
                f"sqft.{bound} must be positive, found {value!r}"
            )

    expected = json.loads(expected_file.read_text(encoding="utf-8-sig"))

    if not isinstance(expected, dict):
        raise ValueError("Expected output must be a JSON object")

    if set(expected) != {HOME_SIZE_KEY}:
        raise ValueError("Expected output must contain only the 'sqft' key")

    if expected[HOME_SIZE_KEY] != home_size_state:
        raise ValueError(
            "Captured sqft state does not match expected output: "
            f"captured={home_size_state!r}, "
            f"expected={expected[HOME_SIZE_KEY]!r}"
        )

    output = {
        "route": parts.path,
        "filter_state": {
            HOME_SIZE_KEY: home_size_state,
        },
    }

    fixture_dir = scenario_dir / "fixture"
    fixture_dir.mkdir(parents=True, exist_ok=True)
    output_file = fixture_dir / "actual_output.json"

    if output_file.exists():
        return "SKIPPED (already exists)"

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=fixture_dir,
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            json.dump(output, temp_file, indent=2, ensure_ascii=False)
            temp_file.write("\n")

        if output_file.exists():
            return "SKIPPED (already exists)"

        os.replace(temp_path, output_file)
        return "CREATED"
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()

def main() -> int:
    scenarios = sorted(path.parent for path in ROOT.rglob("source_url.txt"))
    print(f"Home Size scenarios found: {len(scenarios)}")

    created = skipped = failed = 0

    for scenario in scenarios:
        try:
            result = generate_output(scenario)
            print(f"{result}: {scenario.relative_to(ROOT)}")

            if result == "CREATED":
                created += 1
            else:
                skipped += 1
        except Exception as exc:
            failed += 1
            print(f"FAILED: {scenario.relative_to(ROOT)}")
            print(f"  {type(exc).__name__}: {exc}")

    print("\n========== SUMMARY ==========")
    print(f"Created: {created}")
    print(f"Skipped: {skipped}")
    print(f"Failed:  {failed}")

    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
