import argparse
import json
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from conftest import (
    EVIDENCE_ID,
    EVIDENCE_ROOT,
    EXPECTED_ROUTE,
    PROJECT_ROOT,
    SCENARIOS,
    SENIOR_HOUSING_KEYS,
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import (
    extract_search_query_state,
)


ZILLOW_HOSTS = {
    "www.zillow.com",
    "zillow.com",
}


def read_source_url(scenario_dir):
    source_path = scenario_dir / "source_url.txt"

    if not source_path.is_file():
        raise FileNotFoundError(
            f"Missing source URL: {source_path}"
        )

    url = source_path.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError(
            f"Source URL is empty: {source_path}"
        )

    return url


def validate_source_url(url, scenario_name):
    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(
            f"{scenario_name}: URL must use HTTPS."
        )

    if parsed.netloc.lower() not in ZILLOW_HOSTS:
        raise ValueError(
            f"{scenario_name}: URL must use a Zillow host."
        )

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario_name}: unexpected route "
            f"{parsed.path!r}; expected {EXPECTED_ROUTE!r}."
        )

    query_parameters = parse_qs(
        parsed.query,
        keep_blank_values=True,
    )

    search_states = query_parameters.get(
        "searchQueryState",
        [],
    )

    if len(search_states) != 1:
        raise ValueError(
            f"{scenario_name}: expected exactly one "
            "searchQueryState query parameter."
        )


def extract_senior_housing_state(url, scenario_name):
    search_state = extract_search_query_state(url)

    if not isinstance(search_state, dict):
        raise ValueError(
            f"{scenario_name}: extracted search state "
            "must be a dictionary."
        )

    filter_state = search_state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError(
            f"{scenario_name}: filterState must be "
            "a JSON object."
        )

    return {
        key: filter_state[key]
        for key in SENIOR_HOUSING_KEYS
        if key in filter_state
    }


def atomic_write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = None

    try:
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

        temporary_path.replace(path)

    except Exception:
        if temporary_path is not None:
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

            validate_source_url(
                url,
                scenario_name,
            )

            actual_state = extract_senior_housing_state(
                url,
                scenario_name,
            )

            if actual_state != expected_state:
                raise ValueError(
                    f"{scenario_name}: source URL does not "
                    "match the independent scenario manifest.\n"
                    f"Expected: {expected_state}\n"
                    f"Actual:   {actual_state}"
                )

            # Preserve existing populated actual outputs.
            if output_path.is_file() and not overwrite:
                existing_content = output_path.read_text(
                    encoding="utf-8"
                ).strip()

                if existing_content:
                    print(
                        f"SKIPPED {scenario_name}: "
                        "existing populated output preserved."
                    )
                    skipped += 1
                    continue

            output = {
                "evidence_id": EVIDENCE_ID,
                "scenario": scenario_name,
                "route": EXPECTED_ROUTE,
                "senior_housing": actual_state,
            }

            atomic_write_json(output_path, output)

            print(
                f"GENERATED {scenario_name}: {output_path}"
            )
            generated += 1

        except Exception as exc:
            print(f"FAILED {scenario_name}: {exc}")
            failed += 1

    print("\nGeneration summary")
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")
    print(f"Total:     {len(SCENARIOS)}")

    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "Generate Sold Senior Housing actual URL-state outputs."
        )
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing actual outputs.",
    )

    args = parser.parse_args()

    raise SystemExit(
        generate_outputs(overwrite=args.overwrite)
    )
