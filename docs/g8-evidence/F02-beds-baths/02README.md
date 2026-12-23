# F02 — Beds & Baths

## Purpose
Document bedroom and bathroom minimum selectors, decimal bathroom values, and combined URL-state behavior.

## UI and state model
Bedroom minimums are represented by `filterState.beds.min`; bathroom minimums by `filterState.baths.min`.

| UI selection | Observed state |
|---|---|
| 1+ through 5+ bedrooms | `beds.min = 1`, `2`, `3`, `4`, `5` |
| 1+, 1.5+, 2+, 3+, 4+ bathrooms | `baths.min = 1`, `1.5`, `2`, `3`, `4` |

The decimal value `1.5` is preserved as a number.

## Captured evidence in this folder
- `baseline.json`
- `bedrooms-1-plus.json` through `bedrooms-5-plus.json`
- `bathrooms-1-plus.json`, `bathrooms-1-5-plus.json`, `bathrooms-2-plus.json`, `bathrooms-3-plus.json`, `bathrooms-4-plus.json`
- `combined-bedrooms-1-bathrooms-1.json`
- `combined-bedrooms-2-bathrooms-1-5.json`

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Bedroom minimum values 1–5 | PASS | Each captured under `beds.min`. |
| Bathroom minimum values 1, 1.5, 2, 3, 4 | PASS | Each captured under `baths.min`. |
| Preserve decimal 1.5 | PASS | Numeric decimal retained. |
| Combine 1+ bedroom and 1+ bathroom | PASS | Both keys present. |
| Combine 2+ bedrooms and 1.5+ bathrooms | PASS | `beds.min=2`, `baths.min=1.5`. |
| Maximum values | NOT TESTED | No maximum-value evidence supplied. |
| Clear/reset behavior | NOT TESTED | No explicit cleared capture. |
| Property-level filtering | NOT TESTED | URL-state only. |

## Implementation notes
Keep bedrooms and bathrooms as separate numeric minimum filters. Do not coerce `1.5` to an integer or string. Combined selections must preserve both objects.

## Limitations and outstanding work
The archived evidence supports the listed minimums and two combined cases. It does not establish maximum controls, clear behavior, or result-level correctness.
