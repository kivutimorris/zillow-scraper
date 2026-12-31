"""F10: Zillow Popular Amenities toggles (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment

AMENITY_KEY_MAP: dict[str, str] = {
    "ac": "ac",
    "pool": "pool",
    "waterfront": "wat",
}


def build_amenities_fragment(
    ac: bool | None = None,
    pool: bool | None = None,
    waterfront: bool | None = None,
) -> dict[str, Any]:
  """Build an F10 fragment; keeps 'wat' distinct from Views 'watv'."""
  fragment = empty_fragment()
  inputs = {"ac": ac, "pool": pool, "waterfront": waterfront}

  for name, flag in inputs.items():
    if flag is not None and not isinstance(flag, bool):
      raise TypeError(f"{name} must be a bool or None.")
    zillow_key = AMENITY_KEY_MAP[name]
    if flag is True:
      fragment["filter_state"][zillow_key] = {"value": True}
    else:
      fragment["clear_filter_state_keys"].append(zillow_key)

  return fragment

