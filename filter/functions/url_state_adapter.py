"""URL adapter for replacing Zillow searchQueryState safely."""

from collections.abc import Mapping
from copy import deepcopy
import json
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from filter.functions.validation import validate_json_state

SEARCH_QUERY_STATE_KEY = "searchQueryState"


class SearchQueryStateError(ValueError):
  """Raised when a Zillow URL has invalid searchQueryState data."""


def _decode_search_state(raw_value: str) -> dict[str, Any]:
  """Decode one searchQueryState value and require a JSON object."""
  try:
    state = json.loads(raw_value)
  except (TypeError, json.JSONDecodeError) as exc:
    raise SearchQueryStateError("searchQueryState is not valid JSON.") from exc

  if not isinstance(state, dict):
    raise SearchQueryStateError("searchQueryState must contain a JSON object.")

  validate_json_state(state)
  return state


def extract_search_query_state(url: str) -> dict[str, Any]:
  """Return a copied searchQueryState object from a Zillow URL."""
  if not isinstance(url, str) or not url:
    raise TypeError("url must be a non-empty string.")

  parts = urlsplit(url)
  query_pairs = parse_qsl(parts.query, keep_blank_values=True)

  matching_values = [
      value for key, value in query_pairs if key == SEARCH_QUERY_STATE_KEY
  ]

  if len(matching_values) != 1:
    raise SearchQueryStateError(
        "URL must contain exactly one searchQueryState parameter; "
        f"found {len(matching_values)}."
    )

  return deepcopy(_decode_search_state(matching_values[0]))


def replace_search_query_state(
    url: str,
    search_query_state: Mapping[str, Any],
) -> str:
  """Replace searchQueryState in a URL without mutating input state."""
  if not isinstance(url, str) or not url:
    raise TypeError("url must be a non-empty string.")

  if not isinstance(search_query_state, Mapping):
    raise TypeError("search_query_state must be a mapping.")

  parts = urlsplit(url)
  query_pairs = parse_qsl(parts.query, keep_blank_values=True)

  matching_indexes = [
      index
      for index, (key, _) in enumerate(query_pairs)
      if key == SEARCH_QUERY_STATE_KEY
  ]

  if len(matching_indexes) != 1:
    raise SearchQueryStateError(
        "URL must contain exactly one searchQueryState parameter; "
        f"found {len(matching_indexes)}."
    )

  copied_state = deepcopy(dict(search_query_state))
  validate_json_state(copied_state)

  serialized_state = json.dumps(
      copied_state,
      ensure_ascii=False,
      separators=(",", ":"),
      allow_nan=False,
  )

  replacement_index = matching_indexes[0]
  query_pairs[replacement_index] = (
      SEARCH_QUERY_STATE_KEY,
      serialized_state,
  )

  updated_query = urlencode(query_pairs)

  return urlunsplit((
      parts.scheme,
      parts.netloc,
      parts.path,
      updated_query,
      parts.fragment,
  ))


def merge_fragments_into_url(
    url: str,
    fragments: list[Mapping[str, Any]],
) -> str:
  """Extract, merge, and replace searchQueryState in one operation."""
  from filter.functions.state_merger import merge_filter_fragments

  original_state = extract_search_query_state(url)
  merged_state = merge_filter_fragments(original_state, fragments)
  return replace_search_query_state(url, merged_state)
