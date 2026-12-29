import json
from pathlib import Path
from urllib.parse import urlparse

from filter.functions.url_state_adapter import (
    extract_search_query_state,
)


SCENARIOS = (
    "any",
    "1-plus",
    "2-plus",
    "3-plus",
    "4-plus",
)

EXPECTED_ROUTE = "/homes/for_sale/"


def main() -> None:
    root = Path(__file__).resolve().parent

    for name in SCENARIOS:
        scenario_dir = root / name
        source_path = scenario_dir / "source_url.txt"

        if not source_path.is_file():
            raise FileNotFoundError(
                f"Missing source URL: {source_path}"
            )

        url = source_path.read_text(encoding="utf-8").strip()

        if not url:
            raise ValueError(f"Empty source URL: {source_path}")

        parsed = urlparse(url)

        if parsed.path != EXPECTED_ROUTE:
            raise ValueError(
                f"{name}: unexpected route {parsed.path!r}"
            )

        state = extract_search_query_state(url)

        if not isinstance(state, dict):
            raise ValueError(
                f"{name}: adapter returned a non-object state"
            )

        output = {
            "route": parsed.path,
            "search_query_state": state,
        }

        output_dir = scenario_dir / "fixture"
        output_path = output_dir / "actual_output.json"

        if output_path.exists():
            raise FileExistsError(
                f"Refusing to overwrite existing file: {output_path}"
            )

        output_dir.mkdir(parents=True, exist_ok=True)

        output_path.write_text(
            json.dumps(output, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        print(f"Created: {output_path.relative_to(root)}")

    print(f"\nGenerated {len(SCENARIOS)} actual outputs.")


if __name__ == "__main__":
    main()