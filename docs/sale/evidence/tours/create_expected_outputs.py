import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE_DIR = Path(__file__).resolve().parent

import sys
sys.path.insert(0, str(ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


# Independently authored from the eight captured Zillow source URLs.
EXPECTED = {
    "none": {
        "route": "/homes/for_sale/",
        "filter_state": {},
    },
    "open-house": {
        "route": "/homes/for_sale/1_open/",
        "filter_state": {"open": {"value": True}},
    },
    "3d-tour": {
        "route": "/homes/for_sale/",
        "filter_state": {"3d": {"value": True}},
    },
    "showcase": {
        "route": "/homes/for_sale/",
        "filter_state": {"shwcs": {"value": True}},
    },
    "open-house-and-3d-tour": {
        "route": "/homes/for_sale/1_open/",
        "filter_state": {
            "open": {"value": True},
            "3d": {"value": True},
        },
    },
    "open-house-and-showcase": {
        "route": "/homes/for_sale/1_open/",
        "filter_state": {
            "open": {"value": True},
            "shwcs": {"value": True},
        },
    },
    "3d-tour-and-showcase": {
        "route": "/homes/for_sale/",
        "filter_state": {
            "3d": {"value": True},
            "shwcs": {"value": True},
        },
    },
    "all-selected": {
        "route": "/homes/for_sale/1_open/",
        "filter_state": {
            "open": {"value": True},
            "3d": {"value": True},
            "shwcs": {"value": True},
        },
    },
}

TOUR_KEYS = {"open", "3d", "shwcs"}


def read_source(scenario):
    path = EVIDENCE_DIR / scenario / "source_url.txt"
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Missing or empty source: {path}")

    url = path.read_text(encoding="utf-8-sig").strip()
    parsed = urlsplit(url)

    if parsed.scheme != "https" or parsed.netloc != "www.zillow.com":
        raise ValueError(f"Invalid Zillow URL in {path}")

    if parsed.path not in {
        "/homes/for_sale/",
        "/homes/for_sale/1_open/",
    }:
        raise ValueError(f"Unexpected route in {path}: {parsed.path}")

    state = extract_search_query_state(url)
    if not isinstance(state, dict):
        raise ValueError(f"Adapter returned invalid state for {scenario}")

    return parsed.path, state


def write_json(path, data, overwrite=False):
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        print(f"SKIP existing: {path}")
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)
    print(f"WROTE: {path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing expected_output.json files.",
    )
    args = parser.parse_args()

    for scenario, expected in EXPECTED.items():
        route, state = read_source(scenario)
        observed = state.get("filterState", {})

        # Validate the independently authored expectation against
        # the captured source URL before writing anything.
        if route != expected["route"]:
            raise ValueError(
                f"{scenario}: route mismatch: "
                f"source={route!r}, expected={expected['route']!r}"
            )

        observed_tours = {
            key: value for key, value in observed.items()
            if key in TOUR_KEYS
        }

        if observed_tours != expected["filter_state"]:
            raise ValueError(
                f"{scenario}: Tours state mismatch\n"
                f"Observed: {observed_tours}\n"
                f"Expected: {expected['filter_state']}"
            )

        write_json(
            EVIDENCE_DIR / scenario / "expected_output.json",
            expected,
            args.overwrite,
        )


if __name__ == "__main__":
    main()