r"""Create independently authored expected outputs for Sale HOA-fees evidence.

Run from this directory:
    python .\create_expected_outputs.py
Use --overwrite only when intentionally replacing existing populated files.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from typing import Any

EVIDENCE_ROOT = Path(__file__).resolve().parent
ROUTE = "/homes/for_sale/"
NUMERIC_FEES = {
    "50": 50,
    "100": 100,
    "200": 200,
    "300": 300,
    "400": 400,
    "500": 500,
    "600": 600,
    "700": 700,
    "800": 800,
    "900": 900,
    "1000": 1000,
    "1500": 1500,
    "2000": 2000,
}
EXPECTED_SCENARIO_COUNT = 30


def discover_scenarios() -> list[tuple[Path, bool]]:
    """Return (scenario directory, incomplete-data group) pairs."""
    scenarios: list[tuple[Path, bool]] = []

    for child in sorted(EVIDENCE_ROOT.iterdir()):
        if not child.is_dir() or child.name == "fixture":
            continue

        if child.name == "incomplete-hoa-data":
            for scenario_dir in sorted(child.iterdir()):
                if scenario_dir.is_dir():
                    scenarios.append((scenario_dir, True))
        else:
            scenarios.append((child, False))

    return scenarios


def expected_filter_state(scenario_name: str, incomplete: bool) -> dict[str, Any]:
    if scenario_name == "any":
        return {}

    if scenario_name == "no-hoa-fee":
        state: dict[str, Any] = {"hoa": {"max": 0}}
    elif scenario_name in NUMERIC_FEES:
        state = {"hoa": {"max": NUMERIC_FEES[scenario_name]}}
    else:
        raise ValueError(f"Unexpected HOA scenario folder: {scenario_name!r}")

    # The observed URL captures include nohoa=false only in the standard group.
    if not incomplete:
        state["nohoa"] = {"value": False}

    return state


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace existing populated expected_output.json files",
    )
    args = parser.parse_args()

    scenarios = discover_scenarios()
    if len(scenarios) != EXPECTED_SCENARIO_COUNT:
        raise SystemExit(
            f"Expected {EXPECTED_SCENARIO_COUNT} scenario folders, "
            f"found {len(scenarios)}. Check the evidence folder structure."
        )

    created = skipped = 0
    for scenario_dir, incomplete in scenarios:
        payload = {
            "route": ROUTE,
            "filter_state": expected_filter_state(scenario_dir.name, incomplete),
        }
        output_path = scenario_dir / "expected_output.json"
        result = atomic_write_json(output_path, payload, args.overwrite)
        print(f"{scenario_dir.relative_to(EVIDENCE_ROOT)}: {result}")
        if result == "created":
            created += 1
        else:
            skipped += 1

    print(
        f"\nFinished: {created} created, {skipped} skipped, "
        f"{len(scenarios)} scenarios inspected."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
