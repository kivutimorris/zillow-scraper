import json
import sys
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parent
REPOSITORY_ROOT = ROOT.parents[3]

sys.path.insert(0, str(REPOSITORY_ROOT))

from filter.functions.url_state_adapter import (
    extract_search_query_state,
)


EXPECTED_ROUTE = "/homes/for_sale/"

VALUES = (
    500, 750, 1000, 1250, 1500,
    1750, 2000, 2250, 2500, 2750,
    3000, 3500, 4000, 5000, 7500,
)

SCENARIOS = (
    *[f"min-only/{value}" for value in VALUES],
    "min-only/no-min",
    *[f"max-only/{value}" for value in VALUES],
    "max-only/no-max",
    "min-and-max",
)


def main() -> None:
    generated = 0

    for name in SCENARIOS:
        scenario_dir = ROOT / name
        source_path = scenario_dir / "source_url.txt"

        if not source_path.is_file():
            raise FileNotFoundError(
                f"Missing source URL: {source_path}"
            )

        url = source_path.read_text(encoding="utf-8").strip()

        if not url:
            raise ValueError(f"Empty source URL: {source_path}")

        parsed = urlparse(url)

        if parsed.scheme != "https":
            raise ValueError(f"{name}: unexpected URL scheme")

        if parsed.netloc.lower() not in {
            "www.zillow.com",
            "zillow.com",
        }:
            raise ValueError(f"{name}: unexpected host {parsed.netloc!r}")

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

        print(f"Created: {output_path.relative_to(ROOT)}")
        generated += 1

    print(f"\nGenerated {generated} actual outputs.")


if __name__ == "__main__":
    main()