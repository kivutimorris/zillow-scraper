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

VIEW_KEYS = {
    "cityv",
    "mouv",
    "parkv",
    "watv",
}

ALLOWED_HOSTS = {"zillow.com", "www.zillow.com"}
EXPECTED_ROUTE = "/homes/for_rent/"

def generate_output(scenario_dir: Path) -> str:
    source_file = scenario_dir / "source_url.txt"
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

    view_state = {
        key: filter_state[key]
        for key in sorted(VIEW_KEYS)
        if key in filter_state
    }

    if len(view_state) != 1:
        raise ValueError(
            "Expected exactly one recognized View key, found: "
            f"{sorted(view_state)}"
        )

    key, value = next(iter(view_state.items()))

    if value != {"value": True}:
        raise ValueError(
            f"Expected {key!r} to be {{'value': True}}, found {value!r}"
        )

    output = {
        "route": parts.path,
        "filter_state": view_state,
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
    print(f"Views scenarios found: {len(scenarios)}")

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
