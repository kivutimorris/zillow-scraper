import argparse
import json
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from conftest import (
    EVIDENCE_ROOT,
    EXPECTED_ROUTE,
    PROJECT_ROOT,
    SCENARIOS,
    STORIES_KEYS,
)

ADAPTER_PATH = PROJECT_ROOT / "filter" / "functions"

if str(ADAPTER_PATH) not in sys.path:
    sys.path.insert(0, str(ADAPTER_PATH))

from url_state_adapter import extract_search_query_state


def read_source_url(scenario_dir):
    source_path = scenario_dir / "source_url.txt"

    if not source_path.is_file():
        raise FileNotFoundError(
            f"Missing source URL: {source_path}"
        )

    return source_path.read_text(encoding="utf-8").strip()


def extract_stories_state(url, scenario_name):
    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(
            f"{scenario_name}: URL must use HTTPS."
        )

    if parsed.netloc.lower() != "www.zillow.com":
        raise ValueError(
            f"{scenario_name}: URL must use www.zillow.com."
        )

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario_name}: unexpected route {parsed.path!r}."
        )

    if parsed.query.count("searchQueryState=") != 1:
        raise ValueError(
            f"{scenario_name}: expected exactly one searchQueryState."
        )

    search_state = extract_search_query_state(url)

    filter_state = search_state.get("filterState", {})

    if not isinstance(filter_state, dict):
        raise ValueError(
            f"{scenario_name}: filterState must be a JSON object."
        )

    return {
        key: filter_state[key]
        for key in STORIES_KEYS
        if key in filter_state
    }


def atomic_write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="\n",
        suffix=".tmp",
        prefix=f"{path.stem}_",
        dir=path.parent,
        delete=False,
    ) as temporary_file:
        temporary_path = Path(temporary_file.name)

        json.dump(
            data,
            temporary_file,
            indent=4,
            ensure_ascii=False,
        )
        temporary_file.write("\n")

    try:
        temporary_path.replace(path)
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise


def generate_outputs(overwrite=False):
    generated = 0
    skipped = 0
    failed = 0

    for scenario_name, expected_state in SCENARIOS.items():
        scenario_dir = EVIDENCE_ROOT / scenario_name
        output_path = (
            scenario_dir / "fixture" / "actual_output.json"
        )

        try:
            url = read_source_url(scenario_dir)
            stories_state = extract_stories_state(
                url,
                scenario_name,
            )

            if stories_state != expected_state:
                raise ValueError(
                    f"{scenario_name}: source URL does not match "
                    f"the independent scenario manifest.\n"
                    f"Expected: {expected_state}\n"
                    f"Actual:   {stories_state}"
                )

            if output_path.exists() and not overwrite:
                existing = json.loads(
                    output_path.read_text(encoding="utf-8")
                )

                if existing:
                    print(
                        f"SKIPPED {scenario_name}: "
                        "existing populated output preserved."
                    )
                    skipped += 1
                    continue

            output = {
                "evidence_id": "G9-SOLD-MORE-FILTERS-STORIES-1.0",
                "scenario": scenario_name,
                "route": EXPECTED_ROUTE,
                "stories": stories_state,
            }

            atomic_write_json(output_path, output)

            print(f"GENERATED {scenario_name}: {output_path}")
            generated += 1

        except Exception as exc:
            print(f"FAILED {scenario_name}: {exc}")
            failed += 1

    print("\nGeneration summary")
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")

    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate Sold Stories actual outputs."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual outputs.",
    )

    args = parser.parse_args()

    raise SystemExit(generate_outputs(overwrite=args.overwrite))
