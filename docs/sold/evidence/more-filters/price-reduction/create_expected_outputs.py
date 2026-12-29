import argparse
import json
import os
import tempfile
from pathlib import Path

EVIDENCE_ROOT = Path(__file__).resolve().parent
EXPECTED_ROUTE = "/homes/recently_sold/"

EXPECTED_OUTPUT = {
    "route": EXPECTED_ROUTE,
    "filter_state": {
        "onlyPriceReduction": {
            "value": True,
        },
    },
}


def validate_expected_output(data: dict) -> None:
    if data["route"] != EXPECTED_ROUTE:
        raise ValueError("Unexpected expected-output route.")

    filter_state = data.get("filter_state")

    if not isinstance(filter_state, dict):
        raise ValueError("filter_state must be a dictionary.")

    if set(filter_state) != {"onlyPriceReduction"}:
        raise ValueError("Unexpected filter keys in expected output.")

    price_reduction = filter_state["onlyPriceReduction"]

    if price_reduction != {"value": True}:
        raise ValueError(
            "onlyPriceReduction must be exactly {'value': True}."
        )

    if type(price_reduction["value"]) is not bool:
        raise ValueError("onlyPriceReduction.value must be Boolean.")


def write_json_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    fd, temp_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            json.dump(data, file, indent=2)
            file.write("\n")

        os.replace(temp_name, path)

    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create Sold Price Reduction expected output."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing populated expected-output file.",
    )
    args = parser.parse_args()

    output_path = EVIDENCE_ROOT / "expected_output.json"

    try:
        validate_expected_output(EXPECTED_OUTPUT)

        if output_path.exists() and not args.overwrite:
            existing = output_path.read_text(
                encoding="utf-8-sig"
            ).strip()

            if existing:
                print(f"SKIPPED existing output: {output_path}")
                return 0

        write_json_atomic(output_path, EXPECTED_OUTPUT)

        print(f"CREATED: {output_path}")
        return 0

    except Exception as exc:
        print(f"FAILED: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())