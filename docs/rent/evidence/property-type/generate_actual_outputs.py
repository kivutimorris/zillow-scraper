"""Generate offline Property Type outputs from original Zillow URLs."""

from __future__ import annotations

import argparse
import json
import os
import sys
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit

EVIDENCE_ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = EVIDENCE_ROOT.parents[3]
COMBINATIONS_ROOT = EVIDENCE_ROOT / "combinations"

PROPERTY_TYPE_KEYS = {
    "fr", "r4r", "r4re", "sf",
    "apco", "apa", "con", "tow",
}

if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from filter.functions.url_state_adapter import (  # noqa: E402
    extract_search_query_state,
)


def discover_scenarios() -> list[Path]:
    if not COMBINATIONS_ROOT.is_dir():
        raise FileNotFoundError(COMBINATIONS_ROOT)

    scenarios = sorted(
        path.parent
        for path in COMBINATIONS_ROOT.rglob("source_url.txt")
        if path.is_file()
    )

    if not scenarios:
        raise FileNotFoundError("No source_url.txt files found.")

    return scenarios


def extract_actual_output(url: str) -> dict:
    parts = urlsplit(url)

    if parts.scheme not in {"http", "https"}:
        raise ValueError(f"Invalid URL scheme: {parts.scheme}")

    host = (parts.hostname or "").lower()
    if host != "zillow.com" and not host.endswith(".zillow.com"):
        raise ValueError(f"Not a Zillow URL: {host}")

    state = extract_search_query_state(url)
    filter_state = state.get("filterState")

    if not isinstance(filter_state, dict):
        raise ValueError("filterState must be a JSON object.")

    relevant_state = {
        key: deepcopy(filter_state[key])
        for key in sorted(PROPERTY_TYPE_KEYS)
        if key in filter_state
    }

    return {
        "route": parts.path,
        "filter_state": relevant_state,
    }


def write_output(destination: Path, payload: dict, overwrite: bool) -> None:
    if destination.exists() and not overwrite:
        raise FileExistsError(f"Existing fixture preserved: {destination}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")

    try:
        with temporary.open("w", encoding="utf-8", newline="\n") as file:
            json.dump(payload, file, indent=2, ensure_ascii=False)
            file.write("\n")

        # Recheck immediately before replacement.
        if destination.exists() and not overwrite:
            raise FileExistsError(f"Existing fixture preserved: {destination}")

        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            temporary.unlink()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Explicitly replace existing fixture files.",
    )
    args = parser.parse_args()

    scenarios = discover_scenarios()
    generated = skipped = failed = 0

    print(f"Discovered scenarios: {len(scenarios)}")

    for scenario in scenarios:
        relative = scenario.relative_to(COMBINATIONS_ROOT)
        destination = scenario / "fixture" / "actual_output.json"

        if destination.exists() and not args.overwrite:
            print(f"SKIPPED  {relative} (existing file preserved)")
            skipped += 1
            continue

        try:
            source_path = scenario / "source_url.txt"
            url = source_path.read_text(encoding="utf-8").strip()

            if not url:
                raise ValueError("source_url.txt is empty")

            actual = extract_actual_output(url)
            write_output(destination, actual, args.overwrite)

            print(f"GENERATED {relative}")
            generated += 1

        except Exception as exc:
            print(f"FAILED    {relative}: {type(exc).__name__}: {exc}")
            failed += 1

    print("\nSummary")
    print(f"Generated: {generated}")
    print(f"Preserved: {skipped}")
    print(f"Failed:    {failed}")
    print(f"Total:     {len(scenarios)}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
