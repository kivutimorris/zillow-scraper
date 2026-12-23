# F05 — Tours

## Purpose
Record the three independent Tours checkboxes and their URL-state mappings.

## UI structure
The fieldset legend is `Tours`; option container `data-testid="homeTours-checkbox-list"`. The supplied HTML showed three initially unchecked checkboxes:
- Must have open house — `homeTours_isOpenHousesOnly`
- 3D tour — `homeTours_is3dHome`
- Must have Showcase — `homeTours_isShowcase` (with associated help tooltip)

## Observed URL mapping
| UI option | URL key | Selected state |
|---|---|---|
| Must have open house | `open` | `value=true` |
| 3D tour | `3d` | `value=true` |
| Must have Showcase | `shwcs` | `value=true` |

Pairwise captures showed the keys coexist independently:
- Open house + 3D: `open=true`, `3d=true`
- Open house + Showcase: `open=true`, `shwcs=true`
- 3D + Showcase: `3d=true`, `shwcs=true`

Open-house-only capture also used `/homes/for_sale/1_open/`.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Identify three controls | PASS | Supplied HTML. |
| Capture each option independently | PASS | Individual URL states supplied. |
| Capture all three pairwise combinations | PASS | All three pairs observed. |
| All-three combination | NOT TESTED | No capture supplied. |
| Clear/reset behavior | NOT TESTED | No explicit baseline/cleared capture. |
| Property-level filtering | NOT TESTED | URL-state evidence only. |

All six supplied captures had `isMapVisible=false`; this is a map display setting, not a Tours filter.

## Implementation notes
Implement three independent boolean toggles. Do not make the options mutually exclusive.

## Evidence archive note
The uploaded ZIP contains no F05 capture files. The mapping and pairwise findings are from earlier conversation evidence. Add the original URL/JSON captures and relevant responses when available.
