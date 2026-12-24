import argparse
import json
from pathlib import Path

_ABSENT = object()


def load_state(path: str) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object")

    if "searchQueryState" in data:
        data = data["searchQueryState"]
        if isinstance(data, str):
            data = json.loads(data)
        if not isinstance(data, dict):
            raise ValueError(f"{path}: searchQueryState must be a JSON object")

    state = data.get("filterState", {})
    if not isinstance(state, dict):
        raise ValueError(f"{path}: filterState must be an object")
    return state


def compare_states(before_path: str, after_path: str) -> list[dict]:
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
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args()

    print(json.dumps(
        compare_states(args.before, args.after),
        indent=2,
        ensure_ascii=False,
    ))
