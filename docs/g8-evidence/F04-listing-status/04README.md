# F04 — Listing Status

## Purpose
Document the listing-status controls and their observed URL-state semantics.

## Observed URL mapping
| UI option | URL key | Selected state | Excluded state |
|---|---|---|---|
| Active | `lsact` | absent | `false` |
| Coming Soon | `lscmsn` | absent | `false` |
| Zillow Preview | `lszp` | absent | `false` |
| Accepting backup offers | `abo` | `true` | not captured |
| Pending & under contract | `pnd` | `true` | not captured |

A “None” capture had all five keys absent. The Active, Coming Soon and Zillow Preview captures showed the selected item omitted and the other standard status options set to `false`. The Accepting backup offers and Pending captures included their respective `true` keys and excluded standard statuses.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| None/default state | PASS | No listing-status keys present in supplied URL. |
| Active | PASS | `lsact` omitted; other standard statuses false. |
| Coming Soon | PASS | `lscmsn` omitted; other standard statuses false. |
| Zillow Preview | PASS | `lszp` omitted; other standard statuses false. |
| Accepting backup offers | PASS | `abo=true`; standard statuses excluded. |
| Pending & under contract | PASS | `pnd=true`; standard statuses excluded. |
| Combined status selections | NOT TESTED | No dedicated combined status test. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Important capture distinction
One supplied capture used `/homes/for_sale/` and excluded all five standard listing types (`fsbo`, `fsba`, `nc`, `fore`, `auc`). It is not a valid same-mode listing-status combination comparison and must not be counted as one.

## Implementation notes
Preserve the different semantics: standard status choices use absence for selected and `false` for excluded; `abo` and `pnd` use explicit `true` when selected.

## Evidence archive note
The uploaded ZIP contains no F04 capture files. Findings are based on the earlier URLs supplied in conversation. Original captures should be added when available.
