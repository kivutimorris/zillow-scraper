# F12 — Commute

## Purpose
Document destination autocomplete, coordinate selection, travel mode, time of day, maximum commute duration, the commute-area response and observed search-result count changes.

## UI structure
The supplied HTML showed:
- Destination autocomplete under `Commute time`; input label `Commute location`, placeholder `Enter address, city, state and ZIP code`.
- Travel mode select `commuteMode`: Drive (`driving`), Transit (`transit`), Walk (`walking`), Bike (`biking`).
- Time-of-day select `commuteTimeOfDay`: Now (`now`), Rush hour (`rushHour`), Off-peak (`offPeak`).
- Maximum travel time toggles: Any, 60min, 45min, 30min, 15min.

## URL-state mapping
| UI control | URL state |
|---|---|
| Destination | `filterState.comDest.value` |
| Destination latitude | top-level `commuteLat` |
| Destination longitude | top-level `commuteLng` |
| Drive (observed default) | `comMode` absent |
| Transit | `comMode.value="transit"` |
| Walk | `comMode.value="walking"` |
| Bike | `comMode.value="biking"` |
| Now (observed default) | `comTime` absent |
| Rush hour | `comTime.value="rushHour"` |
| Off-peak | `comTime.value="offPeak"` |
| 15 minutes | `comMax.value=15` |
| 30 minutes | `comMax.value=30` |
| 45 minutes | `comMax.value=45` |
| 60 minutes | `comMax.value=60` |

All four modes, all three time-of-day options and all four non-Any duration options were captured in earlier investigation. An explicit cleared/Any capture was not supplied.

## Autocomplete evidence
The Zillow `GetCommuteDestinationSuggestions` request returned destination suggestions and coordinates. One selected destination was:
`Greeley Rv Park & Campground, E 27th St, Greeley, CO`
with coordinates `40.393322, -104.67152`. A follow-up autocomplete request for the full selected text returned one matching result with the same coordinates.

A prior selected destination was `27 Entertainment, Lincolnway, Valparaiso, IN`, with coordinates `41.471127, -87.07395`.

The user observed five API suggestion results but three rendered `Combobox.Option` elements in the captured DOM. The reason for this discrepancy was not established.

## Network and response evidence
### `fetch-commute`
A `PUT` request to `/api/search/fetch-commute` was observed. Its request body included mode, maximum minutes, time of day and destination latitude/longitude. The response included `commute.view` bounds and a WKT polygon. This is consistent with a reachable-area polygon, but the exact algorithm/provider was not established.

For the selected Greeley destination, the observed bounds were:

| Duration | North | South | East | West |
|---|---:|---:|---:|---:|
| 15 min | 40.528756 | 40.282327 | -104.436041 | -104.854910 |
| 30 min | 40.637500 | 40.135313 | -104.154042 | -105.040976 |

The 30-minute bounds extend farther in all four directions than the 15-minute bounds.

### `GetActiveSearchRefinement`
The destination-selected 15-minute response reported:
- label `15-min drive`
- `maxCommuteTimeInMinutes: 15`
- mode `DRIVING`
- time of day `NOW`

The destination-selected 30-minute response reported corresponding `30-min drive`, `30`, `DRIVING`, `NOW` values.

Both responses showed `commuteDestinationAddress: null`. This field remains unexplained and must not be interpreted as proof that the destination was absent; the URL/autocomplete evidence separately recorded the destination and coordinates.

### `async-create-search-page-state`
The destination-selected 30-minute page-state response archived in this folder contains:
- `totalResultCount: 1649`
- `categoryTotals.cat1.totalResultCount: 1649`
- `mapState.commutePolygonWkt: null`

The earlier destination-selected 15-minute page-state response had 597 results. The difference is 1,052 (approximately 2.76×). This is directionally consistent with the larger 30-minute commute bounds, but the comparison is not a controlled experiment: map bounds differed and identical remaining search conditions/listing snapshots were not established.

A separate destination-absent search had 783 results with the same map bounds as the 15-minute selected search and `comMax=15`, but no `comDest` or commute coordinates. The active-refinement response omitted commute. The 597 vs 783 difference is suggestive of destination-dependent result changes, not proof that every returned property meets a commute threshold.

`commutePolygonWkt` being null in page-state responses does not prove the commute polygon was unused elsewhere in the search pipeline.

## Test scenarios and results
| Scenario | Result | Notes |
|---|---|---|
| Destination autocomplete and coordinate resolution | PASS | Selected suggestion and matching coordinates observed. |
| Travel mode URL states | PASS | Drive default plus transit, walk, bike values observed. |
| Time-of-day URL states | PASS | Now default plus rushHour and offPeak observed. |
| 15/30/45/60 duration URL states | PASS | All non-Any duration values observed. |
| 15-minute active refinement | PASS | `15-min drive`, DRIVING, NOW. |
| 30-minute active refinement | PASS | `30-min drive`, DRIVING, NOW. |
| Commute polygon response | PASS | `fetch-commute` returned bounds and WKT polygon. |
| Result-count differences | PARTIAL | Counts observed; comparisons not fully controlled. |
| Per-property commute eligibility | NOT TESTED | No independent property-level validation. |
| Provider identification | NOT ESTABLISHED | Do not label provider as INRIX. |
| Explicit Any/clear state | NOT TESTED | No confirmed cleared destination/duration capture. |

## Implementation notes
Keep destination text and coordinates as separate state values. Preserve the exact URL key names and observed defaults. Do not assume `commutePolygonWkt` must be populated in page-state JSON. Do not hardcode or claim a third-party commute provider without evidence.

## Privacy and evidence handling
The archived page-state response contains account-related fields. The original file is retained unchanged in the evidence archive, but documentation intentionally omits personal identifiers. Before sharing evidence outside the project, create a separately redacted copy; do not publish raw account/session material.

## Evidence archive note
The ZIP includes the `async-create-search-page-state` response file. Other F12 URLs, request/response bodies and HTML were supplied in earlier conversation but are not included in this ZIP. Add those original evidence captures when available.
