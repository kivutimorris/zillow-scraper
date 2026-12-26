import json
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
EXPECTED_ROUTE = "/homes/recently_sold/"
ALLOWED_HOSTS = {"www.zillow.com", "zillow.com"}

EXPECTED_PRICE = {
    "max-only": {"max": 10000},
    "min-max": {"min": 20000, "max": 30000},
    "min-only": {"min": 10000},
}


def extract_price_output(source_url: str, scenario: str) -> dict:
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

    raw_filter_state = state.get("filterState")
    if not isinstance(raw_filter_state, dict):
        raise ValueError("Adapter filterState is not a dictionary.")

    price = raw_filter_state.get("price")
    if not isinstance(price, dict):
        raise ValueError("Missing or invalid filterState.price.")

    if price != EXPECTED_PRICE[scenario]:
        raise ValueError(
            f"Unexpected price state: expected {EXPECTED_PRICE[scenario]!r}, "
            f"got {price!r}"
        )

    for key, value in price.items():
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"price.{key} must be a positive integer.")

    return {
        "route": parts.path,
        "filter_state": {"price": price},
    }


def write_atomically(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(data, indent=4, ensure_ascii=False) + "\n"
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
    generated = skipped = failed = 0

    for scenario in EXPECTED_PRICE:
        scenario_dir = ROOT / scenario
        source_path = scenario_dir / "source_url.txt"
        expected_path = scenario_dir / "expected_output.json"
        actual_path = scenario_dir / "fixture" / "actual_output.json"

        try:
            if not source_path.is_file():
                raise FileNotFoundError(f"Missing {source_path}")

            if actual_path.exists() and actual_path.stat().st_size > 0:
                print(f"SKIPPED (existing output): {scenario}")
                skipped += 1
                continue

            source_url = source_path.read_text(encoding="utf-8-sig").strip()
            if not source_url:
                raise ValueError("Source URL file is empty.")

            output = extract_price_output(source_url, scenario)

            if expected_path.is_file():
                expected = json.loads(expected_path.read_text(encoding="utf-8-sig"))
                if output != expected:
                    raise ValueError(
                        "Generated output does not match expected_output.json."
                    )

            write_atomically(actual_path, output)
            print(f"PASS: {scenario}")
            generated += 1

        except Exception as exc:
            print(f"FAILED: {scenario}")
            print(f"  {type(exc).__name__}: {exc}")
            failed += 1

    print()
    print(f"Scenarios: {len(EXPECTED_PRICE)}")
    print(f"Generated: {generated}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
