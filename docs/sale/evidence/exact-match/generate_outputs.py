import json
import sys
from pathlib import Path
from urllib.parse import urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state

SCENARIOS = ("studio", "1", "2", "3", "4", "5")


def main():
    for scenario in SCENARIOS:
        scenario_dir = Path(__file__).resolve().parent / scenario
        source_path = scenario_dir / "source_url.txt"
        output_dir = scenario_dir / "fixture"
        output_path = output_dir / "actual_output.json"

        if not source_path.is_file():
            raise FileNotFoundError(source_path)

        if output_path.exists() and output_path.stat().st_size:
            raise FileExistsError(
                f"Refusing to overwrite populated file: {output_path}"
            )

        url = source_path.read_text(encoding="utf-8").strip()
        parsed = urlparse(url)

        if parsed.hostname != "www.zillow.com":
            raise ValueError(f"{scenario}: unexpected host")

        if parsed.path != "/homes/for_sale/":
            raise ValueError(f"{scenario}: unexpected route {parsed.path}")

        state = extract_search_query_state(url)
        filter_state = state.get("filterState", {})

        if "beds" not in filter_state:
            raise ValueError(f"{scenario}: beds is missing from filterState")

        actual = {
            "route": parsed.path,
            "filterState": {
                "beds": filter_state["beds"]
            }
        }

        output_dir.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(actual, indent=2) + "\n",
            encoding="utf-8"
        )

        print(f"Generated: {output_path}")


if __name__ == "__main__":
    main()