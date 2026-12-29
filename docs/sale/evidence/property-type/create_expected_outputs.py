import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/for_sale/"

FALSE = {"value": False}

SCENARIOS = {
    "all": {},
    "houses": {"tow": FALSE, "mf": FALSE, "land": FALSE, "manu": FALSE, "apa": FALSE, "con": FALSE, "apco": FALSE},
    "townhomes": {"apa": FALSE, "con": FALSE, "apco": FALSE, "sf": FALSE, "land": FALSE, "manu": FALSE, "mf": FALSE},
    "multi-family": {"tow": FALSE, "apa": FALSE, "con": FALSE, "apco": FALSE, "sf": FALSE, "land": FALSE, "manu": FALSE},
    "condos-co-ops": {"sf": FALSE, "tow": FALSE, "mf": FALSE, "land": FALSE, "manu": FALSE, "apa": FALSE},
    "lots-land": {"tow": FALSE, "mf": FALSE, "manu": FALSE, "apa": FALSE, "con": FALSE, "apco": FALSE, "sf": FALSE},
    "apartments": {"sf": FALSE, "tow": FALSE, "mf": FALSE, "con": FALSE, "land": FALSE, "manu": FALSE},
    "manufactured": {"tow": FALSE, "mf": FALSE, "apa": FALSE, "con": FALSE, "apco": FALSE, "sf": FALSE, "land": FALSE},
}

PROPERTY_FLAGS = ("tow", "mf", "land", "manu", "apa", "con", "apco", "sf")


def write_json(path, data, overwrite):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")

    try:
        temporary.write_text(
            json.dumps(data, indent=2) + "\n",
            encoding="utf-8",
        )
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
        target = EVIDENCE_DIR / scenario / "expected_output.json"

        if not source.is_file():
            print(f"ERROR {scenario}: source_url.txt missing")
            failures += 1
            continue

        try:
            parts = urlsplit(source.read_text(encoding="utf-8").strip())
            query = parse_qs(parts.query, keep_blank_values=True)
            values = query.get("searchQueryState", [])

            if len(values) != 1:
                raise ValueError("expected exactly one searchQueryState")

            state = json.loads(values[0])

        except Exception as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1
            continue

        if (
            parts.scheme != "https"
            or parts.netloc.lower() not in {"www.zillow.com", "zillow.com"}
        ):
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
            print(
                f"ERROR {scenario}: expected {expected_flags!r}, "
                f"got {captured!r}"
            )
            failures += 1
            continue

        output = {
            "route": parts.path,
            "filter_state": captured,
        }

        try:
            result = write_json(target, output, args.overwrite)
            print(f"{result}: {scenario}/expected_output.json")
        except OSError as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
