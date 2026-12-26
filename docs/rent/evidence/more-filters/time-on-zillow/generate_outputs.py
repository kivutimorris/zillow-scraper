import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = Path(__file__).resolve().parents[5]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


ROUTE = "/homes/for_rent/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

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


def read_source_url(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"Missing source URL: {path}")

    url = path.read_text(encoding="utf-8-sig").strip()

    if not url:
        raise ValueError(f"Empty source URL: {path}")

    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"Expected HTTPS URL: {path}")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected Zillow host: {parsed.hostname}")

    if parsed.path != ROUTE:
        raise ValueError(
            f"Unexpected route in {path}: {parsed.path!r}"
        )

    query = parse_qs(parsed.query, keep_blank_values=True)

    if len(query.get("searchQueryState", [])) != 1:
        raise ValueError(
            f"Expected exactly one searchQueryState in {path}"
        )

    return url


def atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")

        os.replace(temp_name, path)

    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def extract_scoped_output(url: str, expected_value: str | None) -> dict:
    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise TypeError("Adapter did not return a dictionary")

    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError("Adapter output has no valid filterState")

    actual_value = filter_state.get("doz")

    if expected_value is None:
        if "doz" in filter_state:
            raise AssertionError(
                "The Any scenario unexpectedly contains the doz key"
            )
        scoped_filter_state = {}

    else:
        expected_doz = {"value": expected_value}

        if actual_value != expected_doz:
            raise AssertionError(
                f"Expected doz={expected_doz!r}, got {actual_value!r}"
            )

        if not isinstance(actual_value.get("value"), str):
            raise TypeError("The doz value must remain a string")

        scoped_filter_state = {"doz": actual_value}

    return {
        "route": ROUTE,
        "filter_state": scoped_filter_state,
    }


def main() -> None:
    created = 0
    skipped = 0

    for scenario, expected_value in SCENARIOS.items():
        scenario_dir = ROOT / scenario
        source_path = scenario_dir / "source_url.txt"
        output_path = scenario_dir / "fixture" / "actual_output.json"

        url = read_source_url(source_path)
        actual = extract_scoped_output(url, expected_value)

        if output_path.exists() and output_path.stat().st_size > 0:
            print(f"SKIP existing: {scenario}")
            skipped += 1
            continue

        atomic_write(output_path, actual)
        print(f"CREATED: {scenario}")
        created += 1

    print()
    print(f"Created: {created}")
    print(f"Skipped: {skipped}")
    print(f"Total scenarios: {len(SCENARIOS)}")


if __name__ == "__main__":
    main()
