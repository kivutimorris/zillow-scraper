"""Validation helpers for G8 Zillow filter state fragments."""

from collections.abc import Mapping
import json
import math
from typing import Any

from filter.functions.state_contract import validate_fragment


class FilterValidationError(ValueError):
  """Raised when a filter fragment contains invalid state data."""


def _validate_json_value(value: Any, path: str = "value") -> None:
  """Reject values that are not valid JSON data."""
  if value is None or isinstance(value, (bool, str, int)):
    return

  if isinstance(value, float):
    if not math.isfinite(value):
      raise FilterValidationError(f"{path} must not contain NaN or Infinity.")
    return

  if isinstance(value, list):
    for index, item in enumerate(value):
      _validate_json_value(item, f"{path}[{index}]")
    return

  if isinstance(value, dict):
    for key, item in value.items():
      if not isinstance(key, str):
        raise FilterValidationError(
            f"{path} contains a non-string dictionary key."
        )
      _validate_json_value(item, f"{path}.{key}")
    return

  raise FilterValidationError(
      f"{path} contains unsupported JSON value type: {type(value).__name__}."
  )


def validate_json_state(state: Mapping[str, Any]) -> None:
  """Validate a mapping intended for inclusion in searchQueryState."""
  if not isinstance(state, Mapping):
    raise FilterValidationError("Search state must be a mapping.")

  _validate_json_value(dict(state), "searchQueryState")

  try:
    json.dumps(
        dict(state),
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    )
  except (TypeError, ValueError, OverflowError) as exc:
    raise FilterValidationError(
        f"Search state is not JSON serializable: {exc}"
    ) from exc


def validate_filter_fragment(fragment: Mapping[str, Any]) -> dict[str, Any]:
  """Validate the six-field contract and its JSON state values."""
  try:
    validated = validate_fragment(fragment)
  except (TypeError, ValueError) as exc:
    raise FilterValidationError(str(exc)) from exc

  validate_json_state(validated["filter_state"])
  validate_json_state(validated["top_level"])

  return validated
