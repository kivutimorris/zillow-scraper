import json
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[3]

SCENARIOS = [
    "any",
    "1-day",
    "7-days",
    "14-days",
    "30-days",
    "90-days",
    "6-months",
    "12-months",
    "24-months",
    "36-months",
]

sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


def main():
    created = 0
    preserved = 0

    for scenario in SCENARIOS:
        scenario_dir = BASE_DIR / scenario
        source_file = scenario_dir / "source_url.txt"
        actual_file = scenario_dir / "actual_output.json"

        if not source_file.is_file():
            print(f"MISSING SOURCE: {source_file}")
            continue

        if actual_file.exists():
            print(f"PRESERVED: {actual_file}")
            preserved += 1
            continue

        url = source_file.read_text(encoding="utf-8").strip()

        if not url:
            raise ValueError(f"Empty source URL: {source_file}")

        actual_state = extract_search_query_state(url)

        actual_file.write_text(
            json.dumps(actual_state, indent=2) + "\n",
            encoding="utf-8"
        )

        print(f"CREATED: {actual_file}")
        created += 1

    print("\n========== SUMMARY ==========")
    print(f"Created:   {created}")
    print(f"Preserved: {preserved}")
    print(f"Scenarios: {len(SCENARIOS)}")


if __name__ == "__main__":
    main()