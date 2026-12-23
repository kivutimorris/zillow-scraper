# F06 — Garage (within Parking Spots)

## Purpose
Document the “Must have garage” checkbox and its relationship to the existing Parking spots selector.

## UI structure
The supplied HTML placed both controls inside the `Parking spots` fieldset:
- Select `id="parkingSpots"` with Any, 1+, 2+, 3+, 4+.
- Checkbox `id="hasGarage"` labelled “Must have garage”, initially unchecked.

Garage is not a separate top-level filter section.

## Observed URL mapping
| UI control | URL key | Selected state |
|---|---|---|
| Parking spots | `parks` | `min` numeric value |
| Must have garage | `gar` | `value=true` |

Observed states:
1. Garage only, Parking Any: `gar.value=true`, no `parks`.
2. Parking spots 1+ only, garage unchecked: `parks.min=1`, no `gar`.
3. Both: `parks.min=1` and `gar.value=true`.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Identify controls and hierarchy | PASS | Both controls are within Parking spots. |
| Garage alone | PASS | `gar=true`; no `parks`. |
| Parking spots alone | PASS | `parks.min=1`; no `gar`. |
| Combined selection | PASS | Both keys coexist. |
| Clear/reset behavior | NOT TESTED | No explicit cleared capture. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

## Implementation notes
Keep `gar` independent from `parks`, while retaining both controls under the Parking spots UI section. Do not create a separate top-level Garage section.

## Evidence archive note
The uploaded ZIP contains no F06 capture files. Findings come from the earlier HTML and three URLs shared in conversation.
