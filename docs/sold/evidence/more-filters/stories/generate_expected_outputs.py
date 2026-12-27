import argparse
import json
import tempfile
from pathlib import Path

from conftest import (
    EVIDENCE_ROOT,
    EXPECTED_ROUTE,
    EVIDENCE_ID,
    SCENARIOS,
)


def atomic_write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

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

    try:
        temporary_path.replace(path)
    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise


def generate_expected_outputs(overwrite=False):
    generated = 0
    skipped = 0

    for scenario_name, stories_state in SCENARIOS.items():
        scenario_dir = EVIDENCE_ROOT / scenario_name
        output_path = scenario_dir / "expected_output.json"

        expected_output = {
            "evidence_id": EVIDENCE_ID,
            "scenario": scenario_name,
            "route": EXPECTED_ROUTE,
            "stories": stories_state,
        }

        if output_path.exists() and not overwrite:
            print(
                f"SKIPPED {scenario_name}: "
                "existing expected output preserved."
            )
            skipped += 1
            continue

        atomic_write_json(output_path, expected_output)

        print(f"GENERATED {scenario_name}: {output_path}")
        generated += 1

    print("\nExpected-output summary")
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate independent Sold Stories expected outputs."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing expected outputs.",
    )

    args = parser.parse_args()

    generate_expected_outputs(overwrite=args.overwrite)
