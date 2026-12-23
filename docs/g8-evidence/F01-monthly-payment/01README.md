# F01 — Monthly Payment

## Purpose
Capture the Zillow For Sale monthly-payment minimum and maximum controls and establish their URL-state representation.

## UI and state model
The observed control is represented by the `mcp` filter object. The captured example uses a minimum of 1,000 and maximum of 2,000. Values are numeric, not strings.

| UI setting | Observed URL state |
|---|---|
| Minimum monthly payment 1,000 | `filterState.mcp.min = 1000` |
| Maximum monthly payment 2,000 | `filterState.mcp.max = 2000` |
| Cleared/default | `mcp` absent |

## Captured evidence in this folder
- `before.json` — baseline state.
- `after.json` — selected 1,000–2,000 range.
- `cleared.json` — cleared state.
- `comparison.json` — comparison output.
- `after-url.txt` — raw URL text for the selected state.

The archived `after.json` contains `mcp: { "min": 1000, "max": 2000 }`. The archived `cleared.json` contains only the sort filter; `mcp` is absent.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Capture baseline | PASS | `before.json` present. |
| Set min 1,000 / max 2,000 | PASS | Both numeric values captured under `mcp`. |
| Clear monthly-payment range | PASS | `mcp` absent in `cleared.json`. |
| Confirm URL-state representation | PASS | Exact key and values observed. |
| Confirm property-level filtering | NOT TESTED | URL-state capture is not proof each result satisfies the range. |

## Implementation notes
Use `mcp.min` and `mcp.max`. Omit the `mcp` object when no monthly-payment constraint is active. Preserve numeric values.

## Limitations and outstanding work
The evidence establishes URL serialization and clearing. It does not independently establish server-side result correctness, boundary inclusivity, currency/locale behavior, or interactions with every other filter.
