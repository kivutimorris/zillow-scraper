"""Merge independent G8 filter fragments into Zillow search state."""

from collections.abc import Iterable, Mapping
from copy import deepcopy
from typing import Any

from filter.functions.state_contract import FilterStateConflictError
from filter.functions.validation import (
    validate_filter_fragment,
    validate_json_state,
)


def _paths_overlap(
    first: tuple[str, ...],
    second: tuple[str, ...],
) -> bool:
  """Return True when either path is equal to or an ancestor of the other."""
  shortest = min(len(first), len(second))
  return first[:shortest] == second[:shortest]


def _fragment_ownership(
    fragment: dict[str, Any],
    scope: str,
) -> list[tuple[str, tuple[str, ...]]]:
  """Return the state paths owned by a fragment."""
  ownership: list[tuple[str, tuple[str, ...]]] = []

  for key in fragment[scope]:
    ownership.append(("root", (key,)))

  clear_keys_name = f"clear_{scope}_keys"
  clear_paths_name = f"clear_{scope}_paths"

  for key in fragment[clear_keys_name]:
    ownership.append(("root", (key,)))

  for path in fragment[clear_paths_name]:
    ownership.append(("path", path))

  return ownership


def _check_cross_fragment_conflicts(
    fragments: list[dict[str, Any]],
    scope: str,
) -> None:
  """Reject overlapping state ownership across separate fragments."""
  ownership_records: list[tuple[int, str, tuple[str, ...]]] = []

  for index, fragment in enumerate(fragments):
    for kind, path in _fragment_ownership(fragment, scope):
      ownership_records.append((index, kind, path))

  for left_index in range(len(ownership_records)):
    left_fragment, left_kind, left_path = ownership_records[left_index]

    for right_index in range(left_index + 1, len(ownership_records)):
      right_fragment, right_kind, right_path = ownership_records[right_index]

      if left_fragment == right_fragment:
        continue

      if left_path[0] != right_path[0]:
        continue

      if left_kind == "root" or right_kind == "root":
        raise FilterStateConflictError(
            f"Fragments {left_fragment} and {right_fragment} "
            f"both own state key '{left_path[0]}' in {scope}."
        )

      if _paths_overlap(left_path, right_path):
        raise FilterStateConflictError(
            f"Fragments {left_fragment} and {right_fragment} "
            f"have overlapping removal paths in {scope}: "
            f"{left_path} and {right_path}."
        )


def _remove_nested_path(
    target: dict[str, Any],
    path: tuple[str, ...],
) -> None:
  """Remove a nested path safely and prune empty parent dictionaries."""
  if not path:
    return

  parent = target
  parents: list[tuple[dict[str, Any], str]] = []

  for component in path[:-1]:
    child = parent.get(component)

    if not isinstance(child, dict):
      return

    parents.append((parent, component))
    parent = child

  leaf = path[-1]

  if leaf not in parent:
    return

  del parent[leaf]

  for ancestor, component in reversed(parents):
    child = ancestor.get(component)

    if isinstance(child, dict) and not child:
      del ancestor[component]
    else:
      break


def _recursive_update(
    target: dict[str, Any],
    updates: dict[str, Any],
) -> None:
  """Merge nested dictionaries recursively to preserve sibling keys."""
  for key, value in updates.items():
    existing = target.get(key)
    if isinstance(existing, dict) and isinstance(value, dict):
      _recursive_update(existing, value)
    else:
      target[key] = deepcopy(value)


def _apply_scope(
    target: dict[str, Any],
    fragment: dict[str, Any],
    scope: str,
) -> None:
  """Apply removals and updates for one state scope."""
  clear_keys = fragment[f"clear_{scope}_keys"]
  clear_paths = fragment[f"clear_{scope}_paths"]
  updates = fragment[scope]

  for key in clear_keys:
    target.pop(key, None)

  for path in clear_paths:
    _remove_nested_path(target, path)

  _recursive_update(target, updates)


def merge_filter_fragments(
    base_state: Mapping[str, Any],
    fragments: Iterable[Mapping[str, Any]],
) -> dict[str, Any]:
  """Merge validated filter fragments into a copied searchQueryState.

    Non-JSON values raise FilterValidationError (ValueError); a valid JSON
    non-object filterState raises TypeError. Caller inputs remain unchanged.
    """
  if not isinstance(base_state, Mapping):
    raise TypeError("base_state must be a mapping.")

  validate_json_state(base_state)

  merged = deepcopy(dict(base_state))

  if not all(isinstance(key, str) and key for key in merged):
    raise ValueError("base_state must have non-empty string keys.")

  filter_state = merged.get("filterState", {})

  if not isinstance(filter_state, dict):
    raise TypeError(
        "base_state['filterState'] must be a dictionary when present."
    )

  merged["filterState"] = deepcopy(filter_state)

  validated_fragments = [
      deepcopy(validate_filter_fragment(fragment)) for fragment in fragments
  ]

  _check_cross_fragment_conflicts(validated_fragments, "filter_state")
  _check_cross_fragment_conflicts(validated_fragments, "top_level")

  for fragment in validated_fragments:
    _apply_scope(merged["filterState"], fragment, "filter_state")
    _apply_scope(merged, fragment, "top_level")

  validate_json_state(merged)
  return merged
