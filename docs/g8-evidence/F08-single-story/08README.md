# F08 — Single Story Only

## Purpose
Record the Single-story only checkbox under Number of stories.

## UI structure
The supplied HTML showed a fieldset labelled `Number of stories` and a standalone checkbox:
- Label: `Single-story only`
- DOM ID: `singleStory`
- Initially unchecked
- No child options were shown.

## Observed URL mapping
| UI state | URL key | Representation |
|---|---|---|
| Checked | `sto` | `value=true` |
| Unchecked/default | not established | Expected absence is not yet confirmed by a supplied cleared capture. |

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Identify control | PASS | Supplied HTML. |
| Checked state | PASS | `filterState.sto.value=true`. |
| Cleared/default state | NOT TESTED | No baseline/cleared URL supplied. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Represent the checked state as `sto.value=true`. Do not claim the exact cleared serialization until a cleared capture confirms it.

## Evidence archive note
The uploaded ZIP contains no F08 capture files. The selected-state mapping is from the earlier URL supplied in conversation.
