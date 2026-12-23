# F10 — Popular Amenities

## Purpose
Record the Popular amenities toggle cards and their independent URL-state mappings.

## UI structure
The supplied HTML showed three independent toggle cards, each initially `aria-pressed="false"`:
- Must have A/C
- Must have pool
- Waterfront

These are independent toggles, not radio buttons.

## Observed URL mapping
| UI option | URL key | Selected state |
|---|---|---|
| Must have A/C | `ac` | `value=true` |
| Must have pool | `pool` | `value=true` |
| Waterfront | `wat` | `value=true` |

Captured coverage included each option alone, all three pairwise combinations, all three together, and none. The “none” capture had all three keys absent.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| A/C alone | PASS | `ac=true`. |
| Pool alone | PASS | `pool=true`. |
| Waterfront alone | PASS | `wat=true`. |
| All three pairwise combinations | PASS | Keys coexist independently. |
| All three selected | PASS | All three keys present. |
| None/cleared | PASS | All three keys absent. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Implement three independent toggles. Keep `wat` reserved for Popular Amenities → Waterfront; it is distinct from Views → Water (`watv`).

## Evidence archive note
The uploaded ZIP contains no F10 capture files. The complete combination findings are from earlier conversation evidence.
