from __future__ import annotations

import argparse
import json
from pathlib import Path

from filter.functions.url_state_adapter import extract_search_query_state


ROOT = Path(__file__).resolve().parent

SCENARIOS = {
    "include": None,
    "dont-show": "e",
    "only-show": "o",
}

EXPECTED_ROUTE = "/homes/for_sale/"


def validate_state(name: str, state: dict) -> None:
    if not isinstance(state, dict):
        raise ValueError(f"{name}: adapter output must be a JSON object.")

    filters = state.get("filterState", {})

    if not isinstance(filters, dict):
        raise ValueError(f"{name}: filterState must be an object.")

    expected_value = SCENARIOS[name]
    actual = filters.get("55plus")

    if expected_value is None:
        if "55plus" in filters:
            raise ValueError(
                f"{name}: expected 55plus to be omitted, got {actual!r}"
            )
    else:
        expected = {"value": expected_value}
        if actual != expected:
            raise ValueError(
                f"{name}: expected 55plus={expected!r}, got {actual!r}"
            )


def write_json(path: Path, data: dict, overwrite: bool) -> None:
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        raise FileExistsError(
            f"Refusing to overwrite existing output: {path}. "
            "Use --overwrite only when replacement is intended."
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate actual outputs using the shared URL-state adapter."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing existing non-empty actual output files.",
    )
    args = parser.parse_args()

    failures = []

    for name in SCENARIOS:
        source_path = ROOT / name / "source_url.txt"
        output_path = ROOT / name / "fixture" / "actual_output.json"

        try:
            if not source_path.is_file():
                raise FileNotFoundError(f"Missing source: {source_path}")

            source_url = source_path.read_text(encoding="utf-8").strip()
            if not source_url:
                raise ValueError(f"Source URL is empty: {source_path}")

            state = extract_search_query_state(source_url)

            validate_state(name, state)
            write_json(output_path, state, args.overwrite)

            print(f"[OK] {name}: {output_path.relative_to(ROOT)}")

        except Exception as exc:
            failures.append((name, str(exc)))
            print(f"[FAIL] {name}: {exc}")

    if failures:
        print(f"\n{len(failures)} scenario(s) failed.")
        return 1

    print(f"\nGenerated/validated {len(SCENARIOS)} actual output files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())