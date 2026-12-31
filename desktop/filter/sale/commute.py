"""F12: Zillow Commute filter (For Sale)."""

from collections.abc import Mapping
import math
from typing import Any

from filter.functions.state_contract import empty_fragment

COMMUTE_FILTER_STATE_KEYS = ("comDest", "comMode", "comTime", "comMax")
COMMUTE_TOP_LEVEL_KEYS = ("commuteLat", "commuteLng")

NON_DEFAULT_MODES = frozenset({"transit", "walking", "biking"})
ALL_MODES = frozenset({"driving"}) | NON_DEFAULT_MODES

NON_DEFAULT_TIMES = frozenset({"rushHour", "offPeak"})
ALL_TIMES = frozenset({"now"}) | NON_DEFAULT_TIMES

ALLOWED_DURATIONS = frozenset({15, 30, 45, 60})


def _validate_coord(value: Any, name: str, limit: float) -> float:
  if isinstance(value, bool) or not isinstance(value, (int, float)):
    raise TypeError(f"{name} must be a finite number.")
  coord = float(value)
  if not math.isfinite(coord) or not (-limit <= coord <= limit):
    raise ValueError(f"{name} must be within [{-limit}, {limit}].")
  return coord


def build_commute_fragment(
    destination: Mapping[str, Any] | None = None,
    mode: str = "driving",
    time: str = "now",
    max_minutes: int | None = None,
) -> dict[str, Any]:
  """Build an F12 fragment enforcing coordinated destination and coordinate lifecycle."""
  fragment = empty_fragment()

  if destination is None:
    fragment["clear_filter_state_keys"].extend(COMMUTE_FILTER_STATE_KEYS)
    fragment["clear_top_level_keys"].extend(COMMUTE_TOP_LEVEL_KEYS)
    return fragment

  if not isinstance(destination, Mapping):
    raise TypeError("destination must be a mapping or None.")

  text = destination.get("text")
  if not isinstance(text, str) or not text.strip():
    raise ValueError("destination['text'] must be a non-empty string.")

  if "latitude" not in destination or "longitude" not in destination:
    raise ValueError(
        "Active commute destination requires both latitude and longitude."
    )

  lat = _validate_coord(destination["latitude"], "latitude", 90.0)
  lng = _validate_coord(destination["longitude"], "longitude", 180.0)

  if not isinstance(mode, str) or mode not in ALL_MODES:
    raise ValueError(f"Unsupported commute mode: {mode!r}.")
  if not isinstance(time, str) or time not in ALL_TIMES:
    raise ValueError(f"Unsupported commute time: {time!r}.")

  if max_minutes is not None:
    if (
        isinstance(max_minutes, bool)
        or not isinstance(max_minutes, int)
        or max_minutes not in ALLOWED_DURATIONS
    ):
      raise ValueError(
          f"max_minutes must be None or one of {sorted(ALLOWED_DURATIONS)}."
      )

  fragment["filter_state"]["comDest"] = {"value": text.strip()}
  fragment["top_level"]["commuteLat"] = lat
  fragment["top_level"]["commuteLng"] = lng

  if mode == "driving":
    fragment["clear_filter_state_keys"].append("comMode")
  else:
    fragment["filter_state"]["comMode"] = {"value": mode}

  if time == "now":
    fragment["clear_filter_state_keys"].append("comTime")
  else:
    fragment["filter_state"]["comTime"] = {"value": time}

  if max_minutes is None:
    fragment["clear_filter_state_keys"].append("comMax")
  else:
    fragment["filter_state"]["comMax"] = {"value": max_minutes}

  return fragment

