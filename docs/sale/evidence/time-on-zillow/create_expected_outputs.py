import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

SCENARIOS = {
    "any": None,
    "1-day": "1",
    "7-days": "7",
    "14-days": "14",
    "30-days": "30",
    "90-days": "90",
    "6-months": "6m",
    "12-months": "12m",
    "24-months": "24m",
    "36-months": "36m",
}

COMMON_STATE = {
    "pagination": {},
    "isMapVisible": True,
    "mapBounds": {
        "west": -82.27098559472657,
        "east": -81.70381640527344,
        "south": 41.176405258260004,
        "north": 41.72400063631961
    },
    "mapZoom": 11,
    "usersSearchTerm": "",
    "filterState": {
        "sort": {
            "value": "globalrelevanceex"
        }
    },
    "isListVisible": True,
    "listPriceActive": True
}


def build_expected_state(doz_value):
    state = json.loads(json.dumps(COMMON_STATE))

    if doz_value is not None:
        state["filterState"]["doz"] = {
            "value": doz_value
        }

    return state


def main():
    created = 0
    preserved = 0

    for scenario, doz_value in SCENARIOS.items():
        scenario_dir = BASE_DIR / scenario
        expected_file = scenario_dir / "expected_output.json"

        if not scenario_dir.is_dir():
            print(f"MISSING FOLDER: {scenario_dir}")
            continue

        if expected_file.exists():
            print(f"PRESERVED: {expected_file}")
            preserved += 1
            continue

        expected_state = build_expected_state(doz_value)

        expected_file.write_text(
            json.dumps(expected_state, indent=2) + "\n",
            encoding="utf-8"
        )

        print(f"CREATED: {expected_file}")
        created += 1

    print("\n========== SUMMARY ==========")
    print(f"Created:   {created}")
    print(f"Preserved: {preserved}")
    print(f"Scenarios: {len(SCENARIOS)}")


if __name__ == "__main__":
    main()