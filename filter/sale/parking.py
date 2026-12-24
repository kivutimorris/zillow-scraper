"""F06: Zillow garage checkbox filter (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment

GARAGE_KEY_MAP: dict[str, str] = {
    "has_garage": "gar",
}


def build_parking_fragment(
    has_garage: bool | None = None,
) -> dict[str, Any]:
  """Build an F06 fragment for filterState.gar only.

  Minimum parking spots (filterState.parks.min) remains owned by the existing
  G6 builder and is intentionally never emitted or cleared here.
  """
  if has_garage is not None and not isinstance(has_garage, bool):
    raise TypeError("has_garage must be a bool or None.")

  fragment = empty_fragment()
  garage_key = GARAGE_KEY_MAP["has_garage"]
  if has_garage is True:
    fragment["filter_state"][garage_key] = {"value": True}
  else:
    fragment["clear_filter_state_keys"].append(garage_key)

  return fragment
