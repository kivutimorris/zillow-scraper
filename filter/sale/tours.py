"""F05: Zillow tours filter (open house, 3D tours, and Showcase)."""

from typing import Any

from filter.functions.state_contract import empty_fragment

TOUR_KEY_MAP: dict[str, str] = {
    "open_house": "open",
    "tour_3d": "3d",
    "showcase": "shwcs",
}


def build_tours_fragment(
    open_house: bool | None = None,
    tour_3d: bool | None = None,
    showcase: bool | None = None,
) -> dict[str, Any]:
  """Build an F05 fragment; True sets {'value': True}, False/None clears."""
  fragment = empty_fragment()
  inputs = {
      "open_house": open_house,
      "tour_3d": tour_3d,
      "showcase": showcase,
  }

  for name, flag in inputs.items():
    if flag is not None and not isinstance(flag, bool):
      raise TypeError(f"{name} must be a bool or None.")
    zillow_key = TOUR_KEY_MAP[name]
    if flag is True:
      fragment["filter_state"][zillow_key] = {"value": True}
    else:
      fragment["clear_filter_state_keys"].append(zillow_key)

  return fragment
