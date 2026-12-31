"""F13: Zillow Must have price reduction filter (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment


def build_price_reduction_fragment(
    only_price_reduction: bool | None = None,
) -> dict[str, Any]:
  """Build an F13 fragment for filterState.onlyPriceReduction."""
  if only_price_reduction is not None and not isinstance(
      only_price_reduction, bool
  ):
    raise TypeError("only_price_reduction must be a bool or None.")

  fragment = empty_fragment()
  if only_price_reduction is True:
    fragment["filter_state"]["onlyPriceReduction"] = {"value": True}
  else:
    fragment["clear_filter_state_keys"].append("onlyPriceReduction")

  return fragment

