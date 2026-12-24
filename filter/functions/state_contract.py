"""Stage 2 six-field state fragment contract for G8 Zillow filters."""

from collections.abc import Mapping
from copy import deepcopy
from typing import Any

REQUIRED_FRAGMENT_KEYS: tuple[str, ...] = (
    "filter_state",
    "top_level",
    "clear_filter_state_keys",
    "clear_top_level_keys",
    "clear_filter_state_paths",
    "clear_top_level_paths",
)

_REQUIRED_KEY_SET = frozenset(REQUIRED_FRAGMENT_KEYS)


class FilterStateConflictError(ValueError):
    """Raised when filter operations claim conflicting state ownership."""


def empty_fragment() -> dict[str, Any]:
    """Return a fresh six-field G8 filter state fragment."""
    return {
        "filter_state": {},
        "top_level": {},
        "clear_filter_state_keys": [],
        "clear_top_level_keys": [],
        "clear_filter_state_paths": [],
        "clear_top_level_paths": [],
    }


def _validate_state_mapping(value: Any, field_name: str) -> dict[str, Any]:
    """Validate a scope mapping and copy its entries."""
    if not isinstance(value, Mapping):
        raise TypeError(f"{field_name} must be a mapping.")

    copied: dict[str, Any] = {}
    for key, item in value.items():
        if not isinstance(key, str) or not key:
            raise ValueError(f"{field_name} keys must be non-empty strings.")
        copied[key] = deepcopy(item)

    return copied


def _validate_key_list(value: Any, field_name: str) -> list[str]:
    """Validate a list of root keys scheduled for removal."""
    if not isinstance(value, list):
        raise TypeError(f"{field_name} must be a list of non-empty strings.")

    validated: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item:
            raise ValueError(
                f"{field_name} entries must be non-empty strings."
            )
        validated.append(item)

    return validated


def _validate_path_list(
    value: Any,
    field_name: str,
) -> list[tuple[str, ...]]:
    """Validate a list of nested removal paths as tuples of non-empty strings."""
    if not isinstance(value, list):
        raise TypeError(
            f"{field_name} must be a list of non-empty string tuples."
        )

    validated: list[tuple[str, ...]] = []
    for path in value:
        if not isinstance(path, tuple) or not path:
            raise ValueError(
                f"{field_name} entries must be non-empty tuples of strings."
            )
        for component in path:
            if not isinstance(component, str) or not component:
                raise ValueError(
                    f"{field_name} path components must be non-empty strings."
                )
        validated.append(path)

    return validated


def _paths_overlap(
    first: tuple[str, ...],
    second: tuple[str, ...],
) -> bool:
    """Return True when either path equals or is an ancestor of the other."""
    shortest = min(len(first), len(second))
    return first[:shortest] == second[:shortest]


def _check_intra_fragment_conflicts(
    updates: dict[str, Any],
    clear_keys: list[str],
    clear_paths: list[tuple[str, ...]],
    scope: str,
) -> None:
    """Reject conflicting set and clear operations inside one fragment."""
    update_keys = set(updates.keys())
    clear_key_set = set(clear_keys)

    overlap_keys = sorted(update_keys & clear_key_set)
    if overlap_keys:
        raise FilterStateConflictError(
            f"Fragment both sets and clears root key(s) in {scope}: "
            f"{overlap_keys}."
        )

    for path in clear_paths:
        root = path[0]
        if root in update_keys or root in clear_key_set:
            raise FilterStateConflictError(
                f"Fragment has conflicting root and nested path operation "
                f"for '{root}' in {scope}: {path}."
            )

    for left_index in range(len(clear_paths)):
        left_path = clear_paths[left_index]
        for right_index in range(left_index + 1, len(clear_paths)):
            right_path = clear_paths[right_index]
            if _paths_overlap(left_path, right_path):
                raise FilterStateConflictError(
                    f"Fragment has overlapping removal paths in {scope}: "
                    f"{left_path} and {right_path}."
                )


def validate_fragment(fragment: Mapping[str, Any]) -> dict[str, Any]:
    """Validate and normalize a six-field G8 filter state fragment."""
    if not isinstance(fragment, Mapping):
        raise TypeError("Fragment must be a mapping.")

    keys = set(fragment.keys())
    if keys != _REQUIRED_KEY_SET:
        missing = sorted(_REQUIRED_KEY_SET - keys)
        extra = sorted(repr(key) for key in keys - _REQUIRED_KEY_SET)
        raise ValueError(
            f"Fragment must contain exact six contract keys; "
            f"missing={missing}, extra={extra}."
        )

    filter_state = _validate_state_mapping(
        fragment["filter_state"],
        "filter_state",
    )
    top_level = _validate_state_mapping(
        fragment["top_level"],
        "top_level",
    )
    clear_filter_state_keys = _validate_key_list(
        fragment["clear_filter_state_keys"],
        "clear_filter_state_keys",
    )
    clear_top_level_keys = _validate_key_list(
        fragment["clear_top_level_keys"],
        "clear_top_level_keys",
    )
    clear_filter_state_paths = _validate_path_list(
        fragment["clear_filter_state_paths"],
        "clear_filter_state_paths",
    )
    clear_top_level_paths = _validate_path_list(
        fragment["clear_top_level_paths"],
        "clear_top_level_paths",
    )

    _check_intra_fragment_conflicts(
        filter_state,
        clear_filter_state_keys,
        clear_filter_state_paths,
        "filter_state",
    )
    _check_intra_fragment_conflicts(
        top_level,
        clear_top_level_keys,
        clear_top_level_paths,
        "top_level",
    )

    return {
        "filter_state": filter_state,
        "top_level": top_level,
        "clear_filter_state_keys": clear_filter_state_keys,
        "clear_top_level_keys": clear_top_level_keys,
        "clear_filter_state_paths": clear_filter_state_paths,
        "clear_top_level_paths": clear_top_level_paths,
    }
