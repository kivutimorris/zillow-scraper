# F11 — Views

## Purpose
Document the four independent Views toggle cards and their full non-empty combination coverage.

## UI structure
The supplied HTML showed four independent toggle cards, initially `aria-pressed="false"`:
- City
- Mountain
- Park
- Water

These are independent toggles, not radio buttons.

## Observed URL mapping
| UI option | URL key | Selected state |
|---|---|---|
| City | `cityv` | `value=true` |
| Mountain | `mouv` | `value=true` |
| Park | `parkv` | `value=true` |
| Water | `watv` | `value=true` |

Important: Views → Water uses `watv`; Popular Amenities → Waterfront uses `wat`. Do not conflate them.

## Combination coverage
All 15 non-empty combinations were observed:
- 4 individual selections.
- 6 pairwise combinations.
- 4 three-option combinations.
- All four selected.

Each combination contained the expected selected keys with `value=true`, with no extra Views keys in `filterState`.

Some later captures omitted `mapZoom` and other unrelated baseline search-state fields. This does not change the observed Views mappings, but those unrelated fields were not identical across all captures.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Four individual selections | PASS | Each key observed independently. |
| Six pairwise combinations | PASS | All pairwise combinations observed. |
| Four triple combinations | PASS | All triple combinations observed. |
| All four selected | PASS | All four keys present. |
| Full non-empty combination matrix | PASS | 15/15 combinations. |
| Cleared/default state | NOT TESTED | No explicit empty capture established. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Use four independent boolean toggles with the exact keys `cityv`, `mouv`, `parkv`, `watv`.

## Evidence archive note
The uploaded ZIP contains no F11 capture files. Combination findings are based on earlier URL evidence supplied in conversation.
