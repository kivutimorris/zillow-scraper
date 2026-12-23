# F13 — Must Have Price Reduction

## Purpose
Record the `Must have price reduction` checkbox and its URL-state representation.

## UI state and mapping
The two URLs supplied in conversation had the same visible search-state settings and map bounds. The only observed `filterState` difference was:

| UI state | URL state |
|---|---|
| Default / unchecked | `onlyPriceReduction` absent |
| Checked | `onlyPriceReduction.value = true` |

Selected representation:

```json
{
  "onlyPriceReduction": {
    "value": true
  }
}
```

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Default/unchecked URL | PASS | `onlyPriceReduction` absent. |
| Checked URL | PASS | `onlyPriceReduction.value=true`. |
| Compare before/after filter state | PASS | Only observed filter-state change is the price-reduction key. |
| Uncheck after selecting | NOT TESTED | No separate post-selection cleared capture. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Use `onlyPriceReduction.value=true` when checked. Omit the key in the observed default/unchecked state.

## Limitations and outstanding work
The two URLs establish URL-state encoding. They do not independently prove that every returned listing has a price reduction or establish result-count changes.

## Evidence archive note
The uploaded ZIP contains an empty F13 folder. The two source URLs were supplied directly in conversation but no JSON capture files or response bodies were included in the ZIP. Save the original before/after captures into this folder when available; do not create synthetic captures from this prose.
