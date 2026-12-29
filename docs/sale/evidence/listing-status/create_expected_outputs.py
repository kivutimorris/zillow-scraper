import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

SCENARIOS = (
    "active",
    "coming-soon",
    "accepting-backup-offers",
    "pending-and-under-contract",
    "zillow-preview",
)

EXPECTED_ROUTE = "/homes/for_sale/"

EXPECTED_FILTER_STATES = {
    "active": {
        "lszp": {"value": False},
        "lscmsn": {"value": False},
    },
    "coming-soon": {
        "lszp": {"value": False},
        "lsact": {"value": False},
    },
    "accepting-backup-offers": {
        "lszp": {"value": False},
        "lscmsn": {"value": False},
        "lsact": {"value": False},
        "abo": {"value": True},
    },
    "pending-and-under-contract": {
        "lszp": {"value": False},
        "lscmsn": {"value": False},
        "lsact": {"value": False},
        "pnd": {"value": True},
    },
    "zillow-preview": {
        "lscmsn": {"value": False},
        "lsact": {"value": False},
    },
}


def validate_source(group: str) -> None:
    source_path = Path(group) / "source_url.txt"

    if not source_path.is_file():
        raise FileNotFoundError(f"Missing source URL: {source_path}")

    url = source_path.read_text(encoding="utf-8").strip()
    parsed = urlsplit(url)

    if parsed.scheme != "https" or not (
        parsed.hostname == "zillow.com"
        or (parsed.hostname or "").endswith(".zillow.com")
    ):
        raise ValueError(f"{group}: source must be an HTTPS Zillow URL")

    if parsed.path != EXPECTED_ROUTE:
        raise ValueError(
            f"{group}: expected route {EXPECTED_ROUTE}, got {parsed.path}"
        )


def write_json(path: Path, data: dict, overwrite: bool) -> str:
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return "SKIPPED (already populated)"

    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")

    temporary_path.write_text(
        json.dumps(data, indent=2) + "\n",
        encoding="utf-8",
    )
    temporary_path.replace(path)
    return "CREATED"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing expected_output.json files",
    )
    args = parser.parse_args()

    failures = 0

    for group in SCENARIOS:
        try:
            validate_source(group)

            output = {
                "route": EXPECTED_ROUTE,
                "filter_state": EXPECTED_FILTER_STATES[group],
            }

            result = write_json(
                Path(group) / "expected_output.json",
                output,
                args.overwrite,
            )
            print(f"{group}: {result}")

        except Exception as exc:
            failures += 1
            print(f"{group}: FAILED - {exc}")

    print(f"\nScenarios: {len(SCENARIOS)} | Failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
