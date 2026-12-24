"""F11: Zillow Views toggles (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment

VIEW_KEY_MAP: dict[str, str] = {
    "city": "cityv",
    "mountain": "mouv",
    "park": "parkv",
    "water": "watv",
}


def build_views_fragment(
    city: bool | None = None,
    mountain: bool | None = None,
    park: bool | None = None,
    water: bool | None = None,
) -> dict[str, Any]:
  """Build an F11 fragment; keeps 'watv' distinct from Amenities 'wat'."""
  fragment = empty_fragment()
  inputs = {
      "city": city,
      "mountain": mountain,
      "park": park,
      "water": water,
  }

  for name, flag in inputs.items():
    if flag is not None and not isinstance(flag, bool):
      raise TypeError(f"{name} must be a bool or None.")
    zillow_key = VIEW_KEY_MAP[name]
    if flag is True:
      fragment["filter_state"][zillow_key] = {"value": True}
    else:
      fragment["clear_filter_state_keys"].append(zillow_key)

  return fragment

