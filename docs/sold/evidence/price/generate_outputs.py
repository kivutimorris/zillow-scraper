import json
import math
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


ROOT = Path(__file__).resolve().parent
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}
EXPECTED_ROUTE = "/homes/for_rent/"

COMMUTE_FILTER_KEYS = {
    "comDest",
    "comMax",
    "comTime",
    "comMode",
}

COMMUTE_TOP_LEVEL_KEYS = {
    "commuteLat",
    "commuteLng",
}


def extract_commute_output(source_url: str) -> dict:
    parts = urlsplit(source_url)

    if parts.scheme != "https":
        raise ValueError("Source URL must use HTTPS.")

    if parts.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Unexpected Zillow hostname: {parts.hostname!r}")

    if parts.path != EXPECTED_ROUTE:
        raise ValueError(f"Unexpected route: {parts.path!r}")

    query = parse_qs(parts.query, keep_blank_values=True)

    if len(query.get("searchQueryState", [])) != 1:
        raise ValueError("Expected exactly one searchQueryState parameter.")

    state = extract_search_query_state(source_url)

    if not isinstance(state, dict):
        raise ValueError("Adapter did not return a dictionary.")

    raw_filter_state = state.get("filterState", {})

    if not isinstance(raw_filter_state, dict):
        raise ValueError("Adapter filterState is not a dictionary.")

    filter_state = {
        key: raw_filter_state[key]
        for key in COMMUTE_FILTER_KEYS
        if key in raw_filter_state
    }

    top_level = {
        key: state[key]
        for key in COMMUTE_TOP_LEVEL_KEYS
        if key in state
    }

    has_lat = "commuteLat" in top_level
    has_lng = "commuteLng" in top_level

    if has_lat != has_lng:
        raise ValueError("commuteLat and commuteLng must appear together.")

    for key, value in top_level.items():
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError(f"{key} must be a finite number.")

    return {
        "route": parts.path,
        "filter_state": filter_state,
        "top_level": top_level,
    }


def write_atomically(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    content = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_file.write(content)
            temporary_path = Path(temporary_file.name)

        os.replace(temporary_path, path)

    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def main() -> int:
    source_files = sorted(ROOT.rglob("source_url.txt"))

    if not source_files:
        print("ERROR: No source_url.txt files found.")
        return 1

    generated = 0
    skipped = 0
    failed = 0

    for source_path in source_files:
        scenario_dir = source_path.parent
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        try:
            source_url = source_path.read_text(
                encoding="utf-8-sig"
            ).strip()

            if not source_url:
                raise ValueError("Source URL file is empty.")

            output = extract_commute_output(source_url)

            if actual_path.exists() and actual_path.stat().st_size > 0:
                print(f"SKIPPED (existing output): {actual_path.relative_to(ROOT)}")
                skipped += 1
                continue

            write_atomically(actual_path, output)

            print(f"GENERATED: {actual_path.relative_to(ROOT)}")
            generated += 1

        except Exception as exc:
            print(f"FAILED: {source_path.relative_to(ROOT)}")
            print(f"  {type(exc).__name__}: {exc}")
            failed += 1

    print()
    print(f"Source files: {len(source_files)}")
    print(f"Generated:    {generated}")
    print(f"Skipped:      {skipped}")
    print(f"Failed:       {failed}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

