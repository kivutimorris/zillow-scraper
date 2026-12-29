r"""Generate adapter-derived actual outputs for Sale HOA-fees evidence.

Run from this directory:
    $env:PYTHONPATH = "C:\upwork\zillow"
    python .\generate_outputs.py
Use --overwrite only when intentionally replacing existing populated files.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from typing import Any

EVIDENCE_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = Path(__file__).resolve().parents[4]
ROUTE = "/homes/for_sale/"
HOA_KEYS = {"hoa", "nohoa"}
EXPECTED_SCENARIO_COUNT = 30

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state  # noqa: E402


def discover_scenarios() -> list[Path]:
    scenarios: list[Path] = []
    for child in sorted(EVIDENCE_ROOT.iterdir()):
        if not child.is_dir() or child.name == "fixture":
            continue
        if child.name == "incomplete-hoa-data":
            scenarios.extend(
                path for path in sorted(child.iterdir()) if path.is_dir()
            )
        else:
            scenarios.append(child)
    return scenarios


def read_source_url(scenario_dir: Path) -> str:
    source_file = scenario_dir / "source_url.txt"
    if not source_file.is_file():
        raise FileNotFoundError(f"Missing source URL file: {source_file}")

    url = source_file.read_text(encoding="utf-8").strip()
    parsed = urlparse(url)

    if parsed.scheme != "https" or parsed.netloc.lower() not in {
        "zillow.com",
        "www.zillow.com",
    }:
        raise ValueError(f"Not a valid HTTPS Zillow URL: {source_file}")

    if parsed.path != ROUTE:
        raise ValueError(
            f"Unexpected route in {source_file}: {parsed.path!r}; "
            f"expected {ROUTE!r}"
        )

    query_values = parse_qs(parsed.query, keep_blank_values=True)
    if len(query_values.get("searchQueryState", [])) != 1:
        raise ValueError(
            f"Expected exactly one searchQueryState parameter in {source_file}"
        )

    return url


def atomic_write_json(path: Path, payload: dict[str, Any], overwrite: bool) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "skipped (already populated)"

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=str(path.parent),
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise

    return "created"


def extract_actual_output(url: str) -> dict[str, Any]:
    adapter_result = extract_search_query_state(url)
    if not isinstance(adapter_result, dict):
        raise TypeError("URL-state adapter must return a dictionary.")

    adapter_state = adapter_result.get("filterState")
    if not isinstance(adapter_state, dict):
        raise ValueError(
            "Adapter result does not contain a dictionary at 'filterState'."
        )

    # Keep only the two HOA-related keys. Preserve omission and value types.
    hoa_state = {
        key: adapter_state[key]
        for key in ("hoa", "nohoa")
        if key in adapter_state
    }

    return {
        "route": ROUTE,
        "filter_state": hoa_state,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace existing populated fixture/actual_output.json files",
    )
    args = parser.parse_args()

    scenarios = discover_scenarios()
    if len(scenarios) != EXPECTED_SCENARIO_COUNT:
        raise SystemExit(
            f"Expected {EXPECTED_SCENARIO_COUNT} scenario folders, "
            f"found {len(scenarios)}. Check the evidence folder structure."
        )

    created = skipped = 0
    failures = 0

    for scenario_dir in scenarios:
        relative = scenario_dir.relative_to(EVIDENCE_ROOT)
        try:
            source_url = read_source_url(scenario_dir)
            payload = extract_actual_output(source_url)
            output_path = scenario_dir / "fixture" / "actual_output.json"
            result = atomic_write_json(output_path, payload, args.overwrite)
            print(f"{relative}: {result}")
            if result == "created":
                created += 1
            else:
                skipped += 1
        except Exception as exc:
            failures += 1
            print(f"{relative}: ERROR: {exc}")

    print(
        f"\nFinished: {created} created, {skipped} skipped, "
        f"{failures} failed, {len(scenarios)} scenarios inspected."
    )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
