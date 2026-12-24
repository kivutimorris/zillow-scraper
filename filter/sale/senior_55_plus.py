"""F09: Zillow 55+ Communities filter (For Sale)."""

from typing import Any

from filter.functions.state_contract import empty_fragment

ALLOWED_SENIOR_MODES = frozenset({"include", "exclude", "only"})
_VALUE_MAP = {
    "exclude": "e",
    "only": "o",
}


def build_senior_55_plus_fragment(
    mode: str | None = "include",
) -> dict[str, Any]:
  """Build an F09 fragment ('include' omits 55plus; 'exclude' -> 'e'; 'only' -> 'o')."""
  fragment = empty_fragment()

  if mode is None or (isinstance(mode, str) and not mode.strip()):
    fragment["clear_filter_state_keys"].append("55plus")
    return fragment

  if not isinstance(mode, str):
    raise TypeError("mode must be a string or None.")

  normalized = mode.strip()
  if normalized not in ALLOWED_SENIOR_MODES:
    raise ValueError(
        f"Unsupported 55+ mode {normalized!r}; expected one of"
        f" {sorted(ALLOWED_SENIOR_MODES)}."
    )

  if normalized == "include":
    fragment["clear_filter_state_keys"].append("55plus")
  else:
    fragment["filter_state"]["55plus"] = {"value": _VALUE_MAP[normalized]}

  return fragment

