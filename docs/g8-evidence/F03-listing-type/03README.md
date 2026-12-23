# F03 — Listing Type

## Purpose
Record the Listing type checkbox inventory, including options hidden behind “See more”, and the observed URL encoding.

## UI structure
The supplied HTML showed a fieldset labelled `Listing type`, a visible checkbox list (`for-sale-listing-type-checkbox-list`) and a hidden/collapsed list (`for-sale-listing-type-hidden-checkbox-list`).

Visible options:
- Owner posted — DOM ID `for-sale-listing-type_isForSaleByOwner`
- Agent listed — `for-sale-listing-type_isForSaleByAgent`
- New construction — `for-sale-listing-type_isNewConstruction`
- Foreclosures — `for-sale-listing-type_isForSaleForeclosure`
- Auctions — `for-sale-listing-type_isAuction`

Hidden behind “See more”:
- Foreclosed — `for-sale-listing-type-hidden_isPreMarketForeclosure`
- Pre-foreclosures — `for-sale-listing-type-hidden_isPreMarketPreForeclosure`

## Observed URL mapping
| UI option | URL key | Observed representation |
|---|---|---|
| Owner posted | `fsbo` | absent when included; `false` when excluded |
| Agent listed | `fsba` | absent when included; `false` when excluded |
| New construction | `nc` | absent when included; `false` when excluded |
| Foreclosures | `fore` | absent when included; `false` when excluded |
| Auctions | `auc` | absent when included; `false` when excluded |
| Foreclosed | `pmf` | `true` when selected |
| Pre-foreclosures | `pf` | `true` when selected |

The combined standard-options capture contained only the sort key; the five standard option keys were absent, consistent with their default-included state.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Identify visible and hidden controls | PASS | Based on user-supplied HTML. |
| Identify all seven option mappings | PASS | URL-state mappings supplied in conversation. |
| Distinguish default-included standard options from hidden options | PASS | Standard options use absence/false exclusion; hidden options use explicit true selection. |
| Combined hidden-option behavior | NOT TESTED | No combined capture established. |
| Clear/reset behavior | PARTIAL | Default standard-option state observed; full reset behavior not independently tested. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Do not model the five standard options as ordinary `true` flags: their inclusion is represented by omission, and exclusion by `false`. The two hidden options are positive `true` flags. Preserve the visible/expanded UI distinction.

## Evidence archive note
This uploaded ZIP contains the F03 folder but no capture files inside it. The findings above come from the earlier HTML and URL evidence shared in this conversation. Add the original captures/responses to this folder when available; do not fabricate them.
