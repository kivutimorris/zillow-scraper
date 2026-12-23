# F09 — 55+ Communities

## Purpose
Document the mutually exclusive 55+ Communities selector and its default.

## UI structure
The supplied HTML showed a fieldset labelled `55+ Communities` with three radio inputs sharing `name="SeniorCommunity"`:
- Include — `value="i"`, checked by default.
- Don't show — `value="e"`.
- Only show — `value="o"`.

Only one option can be selected at a time.

## Observed URL mapping
| UI option | URL key | Representation |
|---|---|---|
| Include (default) | `55plus` | key absent |
| Don't show | `55plus` | `value="e"` |
| Only show | `55plus` | `value="o"` |

Absence of `55plus` represents the default Include option, not an unselected control.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Identify radio group and default | PASS | Supplied HTML. |
| Include/default | PASS | `55plus` absent. |
| Don't show | PASS | `55plus.value="e"`. |
| Only show | PASS | `55plus.value="o"`. |
| Mutual exclusivity | PASS | Three radio inputs share one name. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Use a mutually exclusive three-option selector. Default to Include and omit the `55plus` key in that state.

## Evidence archive note
The uploaded ZIP contains no F09 capture files. Findings are based on earlier HTML and URLs supplied in conversation.
