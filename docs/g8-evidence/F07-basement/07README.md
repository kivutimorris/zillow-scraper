# F07 — Basement

## Purpose
Document the hierarchical basement checkbox group and its URL-state representation.

## UI structure
The supplied HTML showed:
- Fieldset legend `Basement`.
- Parent checkbox `Has basement`, DOM ID `basementFilters`.
- Child container `basementFilters-subcategory-checkbox-list`.
- Child `Finished`, DOM ID `basementFilters-subcategory_isBasementFinished`, initially checked.
- Child `Unfinished`, DOM ID `basementFilters-subcategory_isBasementUnfinished`, initially checked.

Preserve this parent/child hierarchy; do not flatten the three controls into unrelated top-level filters.

## Observed URL mapping
| UI control | URL key | Selected state |
|---|---|---|
| Has basement parent | `hbas` | `value=true` |
| Finished | `basf` | `value=true` |
| Unfinished | `basu` | `value=true` |

Observed captures:
- Parent + both children: `hbas=true`, `basf=true`, `basu=true`.
- Finished-only child selection: `hbas=true`, `basf=true`, `basu` absent.
- Unfinished-only child selection: `hbas=true`, `basu=true`, `basf` absent.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Identify parent and child controls | PASS | Supplied HTML. |
| Parent with both children | PASS | All three keys present. |
| Finished-only child | PASS | `hbas` and `basf` present; `basu` absent. |
| Unfinished-only child | PASS | `hbas` and `basu` present; `basf` absent. |
| Parent-cleared behavior | NOT TESTED | Not captured. |
| Both children cleared | NOT TESTED | Not captured. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Use `hbas`, `basf` and `basu` as separate state keys but preserve the parent-child UI relationship. Child-specific states observed with `hbas=true`.

## Evidence archive note
The uploaded ZIP contains no F07 capture files. Findings are based on the earlier HTML and URLs supplied in conversation.
