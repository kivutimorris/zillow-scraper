"""F03: Zillow listing type filter (For Sale)."""

from collections.abc import Mapping
from typing import Any

from filter.functions.state_contract import empty_fragment

STANDARD_LISTING_TYPE_KEY_MAP: dict[str, str] = {
    "by_owner": "fsbo",
    "by_agent": "fsba",
    "new_construction": "nc",
    "foreclosure": "fore",
    "auction": "auc",
}

HIDDEN_LISTING_TYPE_KEY_MAP: dict[str, str] = {
    "hidden_foreclosed": "pmf",
    "pre_foreclosure": "pf",
}

LISTING_TYPE_KEY_MAP: dict[str, str] = {
    **STANDARD_LISTING_TYPE_KEY_MAP,
    **HIDDEN_LISTING_TYPE_KEY_MAP,
}


def build_listing_type_fragment(
    selections: Mapping[str, bool | None] | None = None,
) -> dict[str, Any]:
  """Build an F03 fragment matching Zillow's captured encoding.

  - Standard options (fsbo, fsba, nc, fore, auc): True/None omits the key
    (default included); False excludes it with {'value': False}.
  - Hidden options (pmf, pf): True selects with {'value': True};
    False/None omits the key.
  - selections=None clears all seven keys back to default.
  """
  fragment = empty_fragment()

  if selections is None:
    fragment["clear_filter_state_keys"].extend(LISTING_TYPE_KEY_MAP.values())
    return fragment

  if not isinstance(selections, Mapping):
    raise TypeError("selections must be a mapping of option -> bool | None.")

  unknown = sorted(set(selections.keys()) - set(LISTING_TYPE_KEY_MAP))
  if unknown:
    raise ValueError(f"Unsupported listing_type options: {unknown}.")

  for option, flag in selections.items():
    if flag is not None and not isinstance(flag, bool):
      raise TypeError(f"listing_type[{option!r}] must be bool or None.")
    if option in STANDARD_LISTING_TYPE_KEY_MAP:
      zillow_key = STANDARD_LISTING_TYPE_KEY_MAP[option]
      if flag is False:
        fragment["filter_state"][zillow_key] = {"value": False}
      else:
        fragment["clear_filter_state_keys"].append(zillow_key)
    else:
      zillow_key = HIDDEN_LISTING_TYPE_KEY_MAP[option]
      if flag is True:
        fragment["filter_state"][zillow_key] = {"value": True}
      else:
        fragment["clear_filter_state_keys"].append(zillow_key)

  return fragment
