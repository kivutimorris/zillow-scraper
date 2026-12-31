"""F08: Zillow single-story only filter (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment


def build_single_story_fragment(
    single_story_only: bool | None = None,
) -> dict[str, Any]:
  """Build an F08 fragment for filterState.sto.

  Checked sets {'value': True}; unchecked/None clears 'sto' (noting that
  post-selection cleared capture remains unverified in evidence).
  """
  if single_story_only is not None and not isinstance(single_story_only, bool):
    raise TypeError("single_story_only must be a bool or None.")

  fragment = empty_fragment()
  if single_story_only is True:
    fragment["filter_state"]["sto"] = {"value": True}
  else:
    fragment["clear_filter_state_keys"].append("sto")

  return fragment

