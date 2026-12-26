from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parents[4]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state
EXPECTED_ROUTE = "/homes/for_rent/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object: {path}")

    return data

def read_source_url(path: Path) -> str:
    url = path.read_text(encoding="utf-8-sig").strip()

    if not url:
        raise ValueError(f"Source URL is empty: {path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"Expected HTTPS URL: {path}")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected Zillow host: {parsed.hostname}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(f"Unexpected route in {path}: {parsed.path}")

    if not parsed.query:
        raise ValueError(f"Missing URL query: {path}")

    return url

def extract_story_state(url: str) -> dict:
    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise ValueError("Extracted searchQueryState is not an object.")

    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError("URL does not contain a valid filterState object.")

    scoped_state = {}

    if "sto" in filter_state:
        story_value = filter_state["sto"]

        if not isinstance(story_value, dict):
            raise ValueError("The sto filter must be an object.")

        if story_value != {"value": True}:
            raise ValueError(f"Unexpected sto state: {story_value!r}")

        scoped_state["sto"] = story_value

    return {
        "route": EXPECTED_ROUTE,
        "filter_state": scoped_state,
    }

def write_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
        text=True,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

        os.replace(temporary_name, path)
    except Exception:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)
        raise

def main() -> int:
    scenarios = sorted(
        path
        for path in ROOT.iterdir()
        if path.is_dir()
        and (path / "source_url.txt").is_file()
        and (path / "expected_output.json").is_file()
    )

    print(f"Number of Stories scenarios found: {len(scenarios)}")

    created = skipped = failed = 0

    for scenario in scenarios:
        try:
            source_url = read_source_url(scenario / "source_url.txt")
            expected = load_json(scenario / "expected_output.json")
            actual = extract_story_state(source_url)

            if actual != expected:
                raise ValueError(
                    "Extracted state does not match expected_output.json.\n"
                    f"Expected: {expected}\n"
                    f"Actual:   {actual}"
                )

            output_path = scenario / "fixture" / "actual_output.json"

            if output_path.exists():
                print(f"SKIPPED (already exists): {scenario.name}")
                skipped += 1
                continue

            write_json_atomic(output_path, actual)
            print(f"CREATED: {scenario.name}")
            created += 1
        except Exception as error:
            print(f"FAILED: {scenario.name}: {error}")
            failed += 1

    print()
    print(f"Created: {created}")
    print(f"Skipped: {skipped}")
    print(f"Failed:  {failed}")

    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
