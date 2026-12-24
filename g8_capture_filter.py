import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path("g8-evidence")
DEFAULT_FILTER = "F01-monthly-payment"
_ABSENT = object()

def extract_filter_state(url: str) -> tuple[dict, dict]:
    parsed = urlparse(url.strip())
    params = parse_qs(parsed.query)
    raw = params.get("searchQueryState", [None])[0]

    if not raw:
        raise ValueError("URL does not contain searchQueryState.")

    if raw.lstrip().startswith("%"):
        raw = unquote(raw)

    state = json.loads(raw)
    if isinstance(state, str):
        state = json.loads(state)
    if not isinstance(state, dict):
        raise ValueError("searchQueryState is not a JSON object.")

    filter_state = state.get("filterState", {})
    if not isinstance(filter_state, dict):
        raise ValueError("filterState is not a JSON object.")

    return state, filter_state

def save_capture(target: Path, filter_name: str, label: str, url: str) -> None:
    state, filter_state = extract_filter_state(url)
    target.mkdir(parents=True, exist_ok=True)

    output = {
        "capture_metadata": {
            "filter": filter_name,
            "capture": label,
            "captured_at_utc": datetime.now(timezone.utc).isoformat(),
            "source": "User-provided Zillow URL",
            "url": url.strip(),
        },
        "searchQueryState": state,
        "filterState": filter_state,
    }

    path = target / f"{label}.json"
    path.write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nSaved: {path}")
    print("Captured filterState:")
    print(json.dumps(filter_state, indent=2, ensure_ascii=False))

def load_state(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object")

    if "filterState" in data:
        state = data["filterState"]
    else:
        sqs = data.get("searchQueryState", {})
        if isinstance(sqs, str):
            sqs = json.loads(sqs)
        state = sqs.get("filterState", {}) if isinstance(sqs, dict) else None

    if not isinstance(state, dict):
        raise ValueError(f"{path}: filterState must be an object")

    return state

def compare(target: Path, filter_name: str) -> None:
    before_path = target / "before.json"
    after_path = target / "after.json"

    if not before_path.exists() or not after_path.exists():
        print("Both captures are required before comparison.")
        return

    before = load_state(before_path)
    after = load_state(after_path)

    changes = []
    for key in sorted(set(before) | set(after)):
        old = before.get(key, _ABSENT)
        new = after.get(key, _ABSENT)
        if old != new:
            changes.append({
                "key": key,
                "before": "<ABSENT>" if old is _ABSENT else old,
                "after": "<ABSENT>" if new is _ABSENT else new,
            })

    report = {
        "filter": filter_name,
        "comparison": "before versus after",
        "changes": changes,
    }

    report_path = target / "comparison.json"
    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n========== FILTER STATE DIFFERENCES ==========")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print(f"\nReport saved: {report_path}")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("filter", nargs="?", default=DEFAULT_FILTER)
    args = parser.parse_args()

    target = ROOT / args.filter
    print(f"\nG8 Zillow Filter Evidence Capture ({args.filter})")
    print("--------------------------------")

    for label in ("before", "after"):
        url = input(f"\nPaste the actual Zillow URL for {label} capture:\n> ").strip()
        save_capture(target, args.filter, label, url)

    compare(target, args.filter)

if __name__ == "__main__":
    main()
