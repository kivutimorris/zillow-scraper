import argparse
import json
import os
import tempfile
from pathlib import Path

from conftest import SCENARIOS, EXPECTED_ROUTE


EVIDENCE_ROOT = Path(__file__).resolve().parent


def write_expected_output(
    scenario_name: str,
    basement_state: dict,
    overwrite: bool = False,
) -> str:
    scenario_dir = EVIDENCE_ROOT / scenario_name
    output_path = scenario_dir / "expected_output.json"

    if not scenario_dir.is_dir():
        return f"MISSING SCENARIO: {scenario_name}"

    if output_path.exists() and not overwrite:
        return f"SKIPPED (already exists): {scenario_name}"

    expected_output = {
        "route": EXPECTED_ROUTE,
        "basement": basement_state,
    }

    content = json.dumps(
        expected_output,
        indent=4,
        ensure_ascii=False,
    ) + "\n"

    fd, temporary_path = tempfile.mkstemp(
        dir=scenario_dir,
        prefix=".expected_output_",
        suffix=".tmp",
        text=True,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(content)

        os.replace(temporary_path, output_path)

    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)

    return f"CREATED: {scenario_name}"


def main():
    parser = argparse.ArgumentParser(
        description="Generate basement expected_output.json files."
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing expected_output.json files.",
    )

    args = parser.parse_args()

    created = 0
    skipped = 0
    failed = 0

    print("\nBasement Expected Output Generator")
    print("=" * 45)

    for scenario_name, basement_state in SCENARIOS.items():
        result = write_expected_output(
            scenario_name=scenario_name,
            basement_state=basement_state,
            overwrite=args.overwrite,
        )

        print(result)

        if result.startswith("CREATED"):
            created += 1
        elif result.startswith("SKIPPED"):
            skipped += 1
        else:
            failed += 1

    print("\nSummary")
    print("-" * 45)
    print(f"Created: {created}")
    print(f"Skipped: {skipped}")
    print(f"Failed:  {failed}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
