import json
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[3]

SOURCE_URL = BASE_DIR / "source_url.txt"
ACTUAL_OUTPUT = BASE_DIR / "actual_output.json"

sys.path.insert(0, str(PROJECT_ROOT))

from filter.functions.url_state_adapter import extract_search_query_state


def main():
    if not SOURCE_URL.exists():
        raise FileNotFoundError(f"Missing source file: {SOURCE_URL}")

    if ACTUAL_OUTPUT.exists():
        print(f"SKIPPED: {ACTUAL_OUTPUT.name} already exists.")
        print("Existing actual output was preserved.")
        return

    url = SOURCE_URL.read_text(encoding="utf-8").strip()

    if not url:
        raise ValueError("source_url.txt is empty.")

    actual_state = extract_search_query_state(url)

    ACTUAL_OUTPUT.write_text(
        json.dumps(actual_state, indent=2) + "\n",
        encoding="utf-8"
    )

    print(f"CREATED: {ACTUAL_OUTPUT}")


if __name__ == "__main__":
    main()