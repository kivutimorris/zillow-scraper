import json
from pathlib import Path
from urllib.parse import urlparse, parse_qs

EXPECTED = {
    "studio": {"min": 0, "max": 0},
    "1": {"min": 1, "max": 1},
    "2": {"min": 2, "max": 2},
    "3": {"min": 3, "max": 3},
    "4": {"min": 4, "max": 4},
    "5": {"min": 5, "max": 5},
}

ROOT = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()

for scenario, expected_beds in EXPECTED.items():
    scenario_dir = ROOT / scenario
    source_path = scenario_dir / "source_url.txt"
    output_path = scenario_dir / "expected_output.json"

    if not source_path.is_file():
        raise FileNotFoundError(source_path)

    url = source_path.read_text(encoding="utf-8").strip()
    parsed = urlparse(url)

    if parsed.hostname != "www.zillow.com":
        raise ValueError(f"{scenario}: unexpected host {parsed.hostname}")

    if parsed.path != "/homes/for_sale/":
        raise ValueError(f"{scenario}: unexpected route {parsed.path}")

    if output_path.exists() and output_path.stat().st_size:
        raise FileExistsError(
            f"Refusing to overwrite populated file: {output_path}"
        )

    payload = {
        "route": parsed.path,
        "filterState": {
            "beds": expected_beds
        }
    }

    output_path.write_text(
        json.dumps(payload, indent=2) + "\n",
        encoding="utf-8"
    )

    print(f"Created: {output_path}")

print("Expected outputs created for all six scenarios.")