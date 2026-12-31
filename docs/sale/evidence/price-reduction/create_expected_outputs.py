import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
EXPECTED_OUTPUT = BASE_DIR / "expected_output.json"

EXPECTED_STATE = {
    "pagination": {},
    "isMapVisible": True,
    "mapBounds": {
        "west": -81.60497029736328,
        "east": -81.32138570263672,
        "south": 40.817904122087945,
        "north": 41.09378002052839
    },
    "usersSearchTerm": "",
    "filterState": {
        "sort": {
            "value": "globalrelevanceex"
        },
        "onlyPriceReduction": {
            "value": True
        }
    },
    "isListVisible": True,
    "mapZoom": 12,
    "listPriceActive": True
}


def main():
    if EXPECTED_OUTPUT.exists():
        print(f"SKIPPED: {EXPECTED_OUTPUT.name} already exists.")
        print("Existing expected output was preserved.")
        return

    EXPECTED_OUTPUT.write_text(
        json.dumps(EXPECTED_STATE, indent=2) + "\n",
        encoding="utf-8"
    )

    print(f"CREATED: {EXPECTED_OUTPUT}")


if __name__ == "__main__":
    main()