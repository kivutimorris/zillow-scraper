import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


SCENARIOS = (
    "none",
    "open-house",
    "3d-tour",
    "showcase",
    "open-house-and-3d-tour",
    "open-house-and-showcase",
    "3d-tour-and-showcase",
    "all-selected",
)

TOUR_KEYS = {"open", "3d", "shwcs"}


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
        help="Replace existing actual_output.json files.",
    )
    args = parser.parse_args()

    for scenario in SCENARIOS:
        source_path = EVIDENCE_DIR / scenario / "source_url.txt"

        if not source_path.is_file() or source_path.stat().st_size == 0:
            raise ValueError(f"Missing or empty source: {source_path}")

        url = source_path.read_text(encoding="utf-8-sig").strip()
        parsed = urlsplit(url)

        if parsed.scheme != "https" or parsed.netloc != "www.zillow.com":
            raise ValueError(f"Invalid Zillow URL: {source_path}")

        if parsed.path not in {
            "/homes/for_sale/",
            "/homes/for_sale/1_open/",
        }:
            raise ValueError(
                f"Unexpected route for {scenario}: {parsed.path}"
            )

        state = extract_search_query_state(url)
        observed = state.get("filterState", {})

        actual = {
            "route": parsed.path,
            "filter_state": {
                key: value
                for key, value in observed.items()
                if key in TOUR_KEYS
            },
        }

        output_path = (
            EVIDENCE_DIR / scenario / "fixture" / "actual_output.json"
        )
        write_json(output_path, actual, args.overwrite)


if __name__ == "__main__":
    main()