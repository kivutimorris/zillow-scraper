import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


EXPECTED_ROUTE = "/homes/for_sale/"
ZILLOW_HOSTS = {"www.zillow.com", "zillow.com"}


def scenario_directories() -> list[Path]:
    paths = [
        path.parent
        for path in EVIDENCE_DIR.glob("*/source_url.txt")
        if path.parent.is_dir()
    ]

    def sort_key(path: Path) -> tuple[int, int | str]:
        name = path.name
        if name == "no-down-payment":
            return (0, 0)
        if name == "10m+":
            return (2, 10_000_000)
        if name.isdigit():
            return (1, int(name))
        return (3, name)

    return sorted(paths, key=sort_key)


def write_json(path: Path, data: dict, overwrite: bool) -> str:
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")

    try:
        temporary.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()

    return "CREATED"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract Sale Down Payment URL-state fixtures."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing populated actual outputs.",
    )
    args = parser.parse_args()

    scenarios = scenario_directories()
    if not scenarios:
        print("ERROR: no scenario folders containing source_url.txt were found.")
        return 1

    failures = 0

    for scenario_dir in scenarios:
        scenario = scenario_dir.name
        source_path = scenario_dir / "source_url.txt"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        url = source_path.read_text(encoding="utf-8").strip()
        if not url:
            print(f"ERROR {scenario}: source_url.txt is empty")
            failures += 1
            continue

        try:
            parts = urlsplit(url)
            state = extract_search_query_state(url)
        except Exception as exc:
            print(f"ERROR {scenario}: cannot extract URL state: {exc}")
            failures += 1
            continue

        if parts.scheme != "https" or parts.netloc.lower() not in ZILLOW_HOSTS:
            print(f"ERROR {scenario}: source is not an HTTPS Zillow URL")
            failures += 1
            continue

        if parts.path != EXPECTED_ROUTE:
            print(f"ERROR {scenario}: unexpected route {parts.path!r}")
            failures += 1
            continue

        filter_state = state.get("filterState", {})
        if not isinstance(filter_state, dict):
            print(f"ERROR {scenario}: filterState is missing or invalid")
            failures += 1
            continue

        actual_filter_state = {}

        if "mcdp" in filter_state:
            mcdp_state = filter_state["mcdp"]

            if not isinstance(mcdp_state, dict):
                print(f"ERROR {scenario}: captured mcdp is not an object")
                failures += 1
                continue

            value = mcdp_state.get("value")
            if (
                not isinstance(value, int)
                or isinstance(value, bool)
                or value <= 0
            ):
                print(
                    f"ERROR {scenario}: captured mcdp.value is not "
                    f"a positive integer: {value!r}"
                )
                failures += 1
                continue

            actual_filter_state["mcdp"] = mcdp_state

        output = {
            "route": parts.path,
            "filter_state": actual_filter_state,
        }

        try:
            result = write_json(actual_path, output, args.overwrite)
            print(f"{result}: {scenario}/fixture/actual_output.json")
        except OSError as exc:
            print(f"ERROR {scenario}: could not write actual output: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())