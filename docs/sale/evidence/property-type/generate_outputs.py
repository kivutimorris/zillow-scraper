import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

EXPECTED_ROUTE = "/homes/for_sale/"

PROPERTY_FLAGS = (
    "tow", "mf", "land", "manu", "apa", "con", "apco", "sf"
)

SCENARIOS = {
    "all": {},
    "houses": {
        "tow": {"value": False},
        "mf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
    },
    "townhomes": {
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
        "mf": {"value": False},
    },
    "multi-family": {
        "tow": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
    },
    "condos-co-ops": {
        "sf": {"value": False},
        "tow": {"value": False},
        "mf": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
        "apa": {"value": False},
    },
    "lots-land": {
        "tow": {"value": False},
        "mf": {"value": False},
        "manu": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
    },
    "apartments": {
        "sf": {"value": False},
        "tow": {"value": False},
        "mf": {"value": False},
        "con": {"value": False},
        "land": {"value": False},
        "manu": {"value": False},
    },
    "manufactured": {
        "tow": {"value": False},
        "mf": {"value": False},
        "apa": {"value": False},
        "con": {"value": False},
        "apco": {"value": False},
        "sf": {"value": False},
        "land": {"value": False},
    },
}


def write_json(path, data, overwrite):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    try:
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()
    return "CREATED"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    failures = 0

    for scenario, expected_flags in SCENARIOS.items():
        source = EVIDENCE_DIR / scenario / "source_url.txt"
        target = EVIDENCE_DIR / scenario / "fixture" / "actual_output.json"

        if not source.is_file():
            print(f"ERROR {scenario}: source_url.txt missing")
            failures += 1
            continue

        url = source.read_text(encoding="utf-8").strip()

        try:
            parts = urlsplit(url)
            state = extract_search_query_state(url)
        except Exception as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1
            continue

        if parts.scheme != "https" or parts.netloc.lower() not in {"www.zillow.com", "zillow.com"}:
            print(f"ERROR {scenario}: invalid Zillow URL")
            failures += 1
            continue

        if parts.path != EXPECTED_ROUTE:
            print(f"ERROR {scenario}: unexpected route {parts.path!r}")
            failures += 1
            continue

        filter_state = state.get("filterState", {})
        if not isinstance(filter_state, dict):
            print(f"ERROR {scenario}: filterState is not an object")
            failures += 1
            continue

        captured = {
            key: filter_state[key]
            for key in PROPERTY_FLAGS
            if key in filter_state
        }

        if captured != expected_flags:
            print(f"ERROR {scenario}: expected {expected_flags!r}, got {captured!r}")
            failures += 1
            continue

        output = {"route": parts.path, "filter_state": captured}
        try:
            result = write_json(target, output, args.overwrite)
            print(f"{result}: {scenario}/fixture/actual_output.json")
        except OSError as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())