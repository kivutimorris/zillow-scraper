"""F07: Zillow hierarchical basement filter (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment

BASEMENT_KEYS = ("hbas", "basf", "basu")


def build_basement_fragment(
    has_basement: bool = False,
    finished: bool = False,
    unfinished: bool = False,
) -> dict[str, Any]:
  """Build an F07 fragment preserving parent/child basement semantics."""
  for name, flag in (
      ("has_basement", has_basement),
      ("finished", finished),
      ("unfinished", unfinished),
  ):
    if not isinstance(flag, bool):
      raise TypeError(f"{name} must be a bool.")

  if not has_basement and (finished or unfinished):
    raise ValueError(
        "finished and unfinished basement selections require has_basement=True."
    )

  fragment = empty_fragment()
  if not has_basement:
    fragment["clear_filter_state_keys"].extend(BASEMENT_KEYS)
    return fragment

  fragment["filter_state"]["hbas"] = {"value": True}
  if finished:
    fragment["filter_state"]["basf"] = {"value": True}
  else:
    fragment["clear_filter_state_keys"].append("basf")

  if unfinished:
    fragment["filter_state"]["basu"] = {"value": True}
  else:
    fragment["clear_filter_state_keys"].append("basu")

  return fragment

