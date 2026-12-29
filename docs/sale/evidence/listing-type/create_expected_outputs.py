import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

EXPECTED_ROUTE = "/homes/for_sale/"

LISTING_KEYS = ("fsba", "fsbo", "nc", "fore", "auc", "pf", "pmf")
ORDINARY_KEYS = ("fsba", "fsbo", "nc", "fore", "auc")

OMITTED_KEY_BY_SCENARIO = {
    "agent-listed": "fsba",
    "owner-posted": "fsbo",
    "new-construction": "nc",
    "foreclosures": "fore",
    "auctions": "auc",
}

TRUE_FLAG_BY_SCENARIO = {
    "pre-foreclosures": "pf",
    "foreclosed": "pmf",
}

SCENARIO_NAMES = (
    "agent-listed",
    "owner-posted",
    "new-construction",
    "foreclosures",
    "pre-foreclosures",
    "auctions",
    "foreclosed",
)


def expected_filter_state(scenario):
    if scenario in OMITTED_KEY_BY_SCENARIO:
        omitted_key = OMITTED_KEY_BY_SCENARIO[scenario]
        return {
            key: {"value": False}
            for key in ORDINARY_KEYS
            if key != omitted_key
        }

    if scenario in TRUE_FLAG_BY_SCENARIO:
        true_key = TRUE_FLAG_BY_SCENARIO[scenario]
        result = {key: {"value": False} for key in ORDINARY_KEYS}
        result[true_key] = {"value": True}
        return result

    raise KeyError(f"Unknown listing-type scenario: {scenario}")


EVIDENCE_DIR = Path(__file__).resolve().parent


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
    parser = argparse.ArgumentParser(
        description="Create expected listing-type outputs from captured URLs."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing populated expected_output.json files.",
    )
    args = parser.parse_args()

    failures = 0

    for scenario in SCENARIO_NAMES:
        source = EVIDENCE_DIR / scenario / "source_url.txt"
        target = EVIDENCE_DIR / scenario / "expected_output.json"

        if not source.is_file():
            print(f"ERROR {scenario}: source_url.txt missing")
            failures += 1
            continue

        try:
            url = source.read_text(encoding="utf-8").strip()
            parts = urlsplit(url)
            query = parse_qs(parts.query, keep_blank_values=True)
            values = query.get("searchQueryState", [])

            if len(values) != 1:
                raise ValueError("expected exactly one searchQueryState")

            state = json.loads(values[0])
            if not isinstance(state, dict):
                raise ValueError("searchQueryState must be a JSON object")

            if (
                parts.scheme != "https"
                or parts.netloc.lower() not in {"www.zillow.com", "zillow.com"}
            ):
                raise ValueError("invalid Zillow URL")

            if parts.path != EXPECTED_ROUTE:
                raise ValueError(f"unexpected route {parts.path!r}")

            filter_state = state.get("filterState", {})
            if not isinstance(filter_state, dict):
                raise ValueError("filterState is not an object")


            captured = {
                key: filter_state[key]
                for key in LISTING_KEYS
                if key in filter_state
            }
            expected = expected_filter_state(scenario)

            if captured != expected:
                raise ValueError(
                    f"listing-type state mismatch; expected {expected!r}, "
                    f"captured {captured!r}"
                )

            output = {
                "route": parts.path,
                "filter_state": expected,
            }
            result = write_json(target, output, args.overwrite)
            print(f"{result}: {scenario}/expected_output.json")

        except Exception as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
