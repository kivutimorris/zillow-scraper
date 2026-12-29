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


def scenario_value(name: str) -> int | None:
    """Return the authored down-payment value for a scenario folder."""
    if name == "no-down-payment":
        return None

    if name == "10m+":
        return 10_000_000

    if re.fullmatch(r"\d+", name):
        return int(name)

    raise ValueError(f"Unrecognized scenario folder: {name!r}")


def scenario_directories() -> list[Path]:
    """Find scenario folders containing a source_url.txt capture."""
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
        description="Create independently authored Sale Down Payment expectations."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing populated expected outputs.",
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
        expected_path = scenario_dir / "expected_output.json"

        try:
            expected_value = scenario_value(scenario)
        except ValueError as exc:
            print(f"ERROR {scenario}: {exc}")
            failures += 1
            continue

        url = source_path.read_text(encoding="utf-8").strip()
        if not url:
            print(f"ERROR {scenario}: source_url.txt is empty")
            failures += 1
            continue

        try:
            parts = urlsplit(url)
            state = extract_search_query_state(url)
        except Exception as exc:
            print(f"ERROR {scenario}: cannot parse source URL: {exc}")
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

        observed_mcdp = filter_state.get("mcdp")

        if expected_value is None:
            if "mcdp" in filter_state:
                print(
                    f"ERROR {scenario}: expected mcdp to be absent, "
                    f"found {observed_mcdp!r}"
                )
                failures += 1
                continue
            expected_filter_state = {}
        else:
            expected_mcdp = {"value": expected_value}
            if observed_mcdp != expected_mcdp:
                print(
                    f"ERROR {scenario}: captured mcdp {observed_mcdp!r} "
                    f"does not match authored expectation {expected_mcdp!r}"
                )
                failures += 1
                continue
            expected_filter_state = {"mcdp": expected_mcdp}

        output = {
            "route": EXPECTED_ROUTE,
            "filter_state": expected_filter_state,
        }

        try:
            result = write_json(expected_path, output, args.overwrite)
            print(f"{result}: {scenario}/expected_output.json")
        except OSError as exc:
            print(f"ERROR {scenario}: could not write expected output: {exc}")
            failures += 1

    print(f"\nCompleted with {failures} error(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())