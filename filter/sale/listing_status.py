"""F04: Zillow listing status filter (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment

STANDARD_STATUS_KEY_MAP: dict[str, str] = {
    "active": "lsact",
    "coming_soon": "lscmsn",
    "zillow_preview": "lszp",
}

REFINEMENT_STATUS_KEY_MAP: dict[str, str] = {
    "accepting_backup_offers": "abo",
    "pending_under_contract": "pnd",
}

LISTING_STATUS_KEY_MAP: dict[str, str] = {
    **STANDARD_STATUS_KEY_MAP,
    **REFINEMENT_STATUS_KEY_MAP,
}


def build_listing_status_fragment(
    status: str | None = None,
) -> dict[str, Any]:
  """Build an F04 fragment matching Zillow's captured status semantics.

  - None or blank: clear all five keys.
  - Standard status ('active', 'coming_soon', 'zillow_preview'): omit the
    chosen key, set the other standard keys to {'value': False}, and clear
    both refinement keys.
  - Refinement ('accepting_backup_offers', 'pending_under_contract'): set the
    chosen refinement to {'value': True}, clear the other refinement, and set
    all three standard keys to {'value': False}.
  """
  fragment = empty_fragment()

  if status is None or (isinstance(status, str) and not status.strip()):
    fragment["clear_filter_state_keys"].extend(LISTING_STATUS_KEY_MAP.values())
    return fragment

  if not isinstance(status, str):
    raise TypeError("status must be a string or None.")

  normalized = status.strip()
  if normalized not in LISTING_STATUS_KEY_MAP:
    raise ValueError(f"Unsupported listing_status option: {normalized!r}.")

  if normalized in STANDARD_STATUS_KEY_MAP:
    for option, zillow_key in STANDARD_STATUS_KEY_MAP.items():
      if option != normalized:
        fragment["filter_state"][zillow_key] = {"value": False}

    fragment["clear_filter_state_keys"].extend(
        REFINEMENT_STATUS_KEY_MAP.values()
    )
  else:
    for option, zillow_key in REFINEMENT_STATUS_KEY_MAP.items():
      if option == normalized:
        fragment["filter_state"][zillow_key] = {"value": True}
      else:
        fragment["clear_filter_state_keys"].append(zillow_key)
    for zillow_key in STANDARD_STATUS_KEY_MAP.values():
      fragment["filter_state"][zillow_key] = {"value": False}

  return fragment
