from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


ROOT = Path(__file__).resolve().parents[5]
EVIDENCE_DIR = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"
FILTER_KEY = "sqft"

SIZES = (
    500,
    750,
    1000,
    1250,
    1500,
    1750,
    2000,
    2250,
    2500,
    2750,
    3000,
    3500,
    4000,
    5000,
    7500,
)


def build_expected_manifest() -> dict[str, dict]:
    """Independent expected states, keyed by scenario directory."""
    manifest: dict[str, dict] = {}

    for size in SIZES:
        manifest[f"max-only/{size}"] = {
            "filter_state": {"sqft": {"max": size}},
            "route": EXPECTED_ROUTE,
        }

    manifest["max-only/no-max"] = {
        "filter_state": {},
        "route": EXPECTED_ROUTE,
    }

    manifest["min-and-max"] = {
        "filter_state": {"sqft": {"min": 2250, "max": 7500}},
        "route": EXPECTED_ROUTE,
    }

    for size in SIZES:
        manifest[f"min-only/{size}"] = {
            "filter_state": {"sqft": {"min": size}},
            "route": EXPECTED_ROUTE,
        }

    manifest["min-only/no-min"] = {
        "filter_state": {},
        "route": EXPECTED_ROUTE,
    }

    return manifest


def atomic_write_json(path: Path, data: dict) -> None:
    """Write JSON atomically without leaving partial output files."""
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
        text=True,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")

        os.replace(temporary_name, path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise


def read_source_url(source_path: Path) -> str:
    content = source_path.read_text(encoding="utf-8").strip()

    if not content:
        raise ValueError(f"Empty source URL: {source_path}")

    # Each source file must contain exactly one URL.
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    if len(lines) != 1:
        raise ValueError(
            f"Expected exactly one URL in {source_path}; found {len(lines)}"
        )

    return lines[0]


def validate_source_url(url: str, scenario: str) -> None:
    parsed = urlsplit(url)

    if parsed.scheme != "https":
        raise ValueError(f"{scenario}: URL must use HTTPS")

    if parsed.hostname != "www.zillow.com":
        raise ValueError(f"{scenario}: unexpected Zillow host: {parsed.hostname}")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{scenario}: expected route {EXPECTED_ROUTE!r}, "
            f"got {parsed.path!r}"
        )

    query = parse_qs(parsed.query, keep_blank_values=True)

    if len(query.get("searchQueryState", [])) != 1:
        raise ValueError(
            f"{scenario}: expected exactly one searchQueryState parameter"
        )


def extract_actual_output(url: str, scenario: str) -> dict:
    """Use the shared adapter; keep route extraction separate."""
    from filter.functions.url_state_adapter import extract_search_query_state

    state = extract_search_query_state(url)

    if not isinstance(state, dict):
        raise TypeError(f"{scenario}: adapter did not return a dictionary")

    filter_state = state.get("filterState", {})
    if not isinstance(filter_state, dict):
        raise TypeError(f"{scenario}: filterState is not a dictionary")

    actual_filter_state = {}

    if FILTER_KEY in filter_state:
        sqft_state = filter_state[FILTER_KEY]

        if not isinstance(sqft_state, dict):
            raise TypeError(f"{scenario}: sqft state is not a dictionary")

        # Do not silently accept unexpected sqft fields.
        if set(sqft_state) - {"min", "max"}:
            raise ValueError(
                f"{scenario}: unexpected sqft fields: "
                f"{sorted(set(sqft_state) - {'min', 'max'})}"
            )

        for bound, value in sqft_state.items():
            if type(value) is not int:
                raise TypeError(
                    f"{scenario}: sqft.{bound} must be an integer, "
                    f"got {type(value).__name__}"
                )

        actual_filter_state[FILTER_KEY] = sqft_state

    return {
        "filter_state": actual_filter_state,
        "route": urlsplit(url).path,
    }


def write_if_missing(path: Path, data: dict) -> bool:
    """Never overwrite an existing populated output."""
    if path.exists() and path.stat().st_size > 0:
        return False

    atomic_write_json(path, data)
    return True


def main() -> int:
    manifest = build_expected_manifest()

    generated_expected = 0
    skipped_expected = 0
    generated_actual = 0
    skipped_actual = 0
    failed = 0

    print(f"Evidence directory: {EVIDENCE_DIR}")
    print(f"Repository root:    {ROOT}")
    print(f"Manifest scenarios: {len(manifest)}")
    print()

    for scenario, expected in manifest.items():
        scenario_dir = EVIDENCE_DIR / Path(scenario)
        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        try:
            if not source_path.is_file():
                raise FileNotFoundError(f"Missing source URL: {source_path}")

            url = read_source_url(source_path)
            validate_source_url(url, scenario)

            actual = extract_actual_output(url, scenario)

            # Validate the adapter result against the independent manifest
            # before writing either output.
            if actual != expected:
                raise AssertionError(
                    f"{scenario}: adapter output differs from manifest\n"
                    f"Expected: {json.dumps(expected, indent=2)}\n"
                    f"Actual:   {json.dumps(actual, indent=2)}"
                )

            if write_if_missing(expected_path, expected):
                generated_expected += 1
                print(f"[EXPECTED GENERATED] {scenario}")
            else:
                skipped_expected += 1
                print(f"[EXPECTED PRESERVED] {scenario}")

            if write_if_missing(actual_path, actual):
                generated_actual += 1
                print(f"[ACTUAL GENERATED]   {scenario}")
            else:
                skipped_actual += 1
                print(f"[ACTUAL PRESERVED]   {scenario}")

        except Exception as exc:
            failed += 1
            print(f"[FAILED] {scenario}: {exc}")

    print("\nGeneration summary")
    print("------------------")
    print(f"Scenarios:          {len(manifest)}")
    print(f"Expected generated: {generated_expected}")
    print(f"Expected skipped:   {skipped_expected}")
    print(f"Actual generated:   {generated_actual}")
    print(f"Actual skipped:     {skipped_actual}")
    print(f"Failed:             {failed}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    raise SystemExit(main())
