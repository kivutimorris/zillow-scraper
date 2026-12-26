# G9-RENT-COMMUTE-TIME-1.0

**Status:** VALIDATED  
**Date:** 2026-12-26  
**Category:** Rent — More Filters — Commute Time

## 1. Purpose

Document the observed Zillow Rent URL-state behavior for the Commute Time filter.

This evidence covers:

- Selected commute destination.
- Maximum travel time.
- Time of day.
- Travel mode.
- Destination coordinates stored outside `filterState`.

The purpose is to establish a reproducible reference for the observed URL state, not to authorize application or shared-adapter changes.

## 2. Evidence Scope

A total of **13 scenarios** were captured and validated.

| Group | Scenarios | Count |
|---|---|---:|
| Destination | selected | 1 |
| Maximum travel time | Any, 15, 30, 45, 60 minutes | 5 |
| Time of day | Now, Off-peak, Rush hour | 3 |
| Travel mode | Drive, Transit, Walk, Bike | 4 |
| **Total** | | **13** |

All 13 source URLs use:

- Host: `www.zillow.com`
- Route: `/homes/for_rent/`
- A shared selected destination: `35 Mm Pictures, Lear Rd, Avon Lake, OH`
- Destination coordinates:
  - Latitude: `41.505985`
  - Longitude: `-81.98806`

Shared unrelated filter state, including the `fr` flag, is excluded from the scoped commute outputs.

## 3. Confirmed URL-State Mapping

### 3.1 Destination

The selected destination is stored in:

`filterState.comDest.value`

The selected destination in this scenario set is:

`35 Mm Pictures, Lear Rd, Avon Lake, OH`

Coordinates are stored at the top level of `searchQueryState`, not inside `filterState`:

| Field | Observed value |
|---|---:|
| `commuteLat` | `41.505985` |
| `commuteLng` | `-81.98806` |

Both coordinate fields are retained in the evidence output.

### 3.2 Maximum travel time

The maximum travel-time key is:

`filterState.comMax.value`

| UI selection | Observed URL state |
|---|---|
| Any | `comMax` omitted |
| 15 min | `{"value": 15}` |
| 30 min | `{"value": 30}` |
| 45 min | `{"value": 45}` |
| 60 min | `{"value": 60}` |

The Any scenario omits `comMax`; it does not encode an explicit `false`, `null`, or empty value.

### 3.3 Time of day

The time-of-day key is:

`filterState.comTime.value`

| UI selection | Observed URL state |
|---|---|
| Now | `comTime` omitted |
| Off-peak | `{"value": "offPeak"}` |
| Rush hour | `{"value": "rushHour"}` |

The Now scenario omits `comTime`. Do not replace this omission with an assumed explicit default value.

### 3.4 Travel mode

The travel-mode key is:

`filterState.comMode.value`

| UI selection | Observed URL state |
|---|---|
| Drive | `comMode` omitted |
| Transit | `{"value": "transit"}` |
| Walk | `{"value": "walking"}` |
| Bike | `{"value": "biking"}` |

The Drive scenario does not contain an explicit `comMode` value.

**Important scenario limitation:** All four travel-mode captures contain `comTime.value = "rushHour"`. Therefore, these captures establish the observed mode values in the Rush-hour context, not isolated travel-mode behavior under Now.

## 4. Scenario Inventory

| Scenario | Confirmed commute state |
|---|---|
| `destination/selected` | Destination and coordinates |
| `max-travel-time/any` | Destination and coordinates; `comMax` omitted |
| `max-travel-time/15-min` | `comMax.value = 15` |
| `max-travel-time/30-min` | `comMax.value = 30` |
| `max-travel-time/45-min` | `comMax.value = 45` |
| `max-travel-time/60-min` | `comMax.value = 60` |
| `time-of-day/now` | `comTime` omitted |
| `time-of-day/off-peak` | `comTime.value = "offPeak"` |
| `time-of-day/rush-hour` | `comTime.value = "rushHour"` |
| `travel-mode/drive` | `comTime.value = "rushHour"`; `comMode` omitted |
| `travel-mode/transit` | `comTime.value = "rushHour"`; `comMode.value = "transit"` |
| `travel-mode/walk` | `comTime.value = "rushHour"`; `comMode.value = "walking"` |
| `travel-mode/bike` | `comTime.value = "rushHour"`; `comMode.value = "biking"` |

The destination and coordinate fields are retained in the relevant scenario outputs.

## 5. Rent UI Evidence

The Rent Commute Time HTML snippet confirms the presence of:

- Destination autocomplete labelled `Commute location`.
- Destination input placeholder: `Enter address, city, state and ZIP code`.
- Travel-mode control with Drive, Transit, Walk, and Bike options.
- Time-of-day control with Now, Rush hour, and Off-peak options.
- Maximum travel-time options: Any, 60 min, 45 min, 30 min, and 15 min.

Relevant DOM identifiers:

- `commuteMode`
- `commuteTimeOfDay`

These HTML observations establish the UI labels, options, and control identifiers. They do not independently establish URL-state mappings. Those mappings are based on captured URL evidence.

## 6. Commute API Observation

A separate Rent network capture documented a commute request:

**Method:** `PUT`  
**Endpoint:** `/api/search/fetch-commute`  
**Status:** `200 OK`

The observed request payload contained:

- Destination latitude: `34.392136`
- Destination longitude: `-103.32801`
- Maximum time: `15`
- Mode: `driving`
- Time of day: `now`

The response contained a `commute.view` object with geographic bounds and a WKT polygon.

This API capture uses a different destination from the 13 Avon Lake URL scenarios. It is supplementary network evidence and must not be merged into those fixtures.

The response demonstrates that the endpoint returned commute-view data for this request. It does not establish the underlying routing provider or algorithm.

## 7. Output Schema

Each generated `actual_output.json` uses this structure:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "comDest": {
      "value": "35 Mm Pictures, Lear Rd, Avon Lake, OH"
    }
  },
  "top_level": {
    "commuteLat": 41.505985,
    "commuteLng": -81.98806
  }
}
```

The example illustrates the destination scenario. Other scenarios include `comMax`, `comTime`, and `comMode` only when present in their captured URL state.

The output preserves:

- Omitted keys as omitted keys.
- Numeric values as numbers.
- String values as strings.
- Top-level coordinate fields separately from `filterState`.

Unrelated filter state is excluded from the scoped commute evidence.

## 8. Generator and Test Validation

### Generator

`generate_outputs.py` uses the shared URL-state adapter:

`filter.functions.url_state_adapter.extract_search_query_state`

The generator:

1. Reads each scenario's `source_url.txt`.
2. Validates HTTPS, Zillow hostname, route, and query state.
3. Extracts the captured search state.
4. Scopes the output to the commute-related fields.
5. Retains top-level destination coordinates.
6. Writes `fixture/actual_output.json` atomically.
7. Preserves existing populated outputs and replaces zero-byte placeholders.

### Tests

The category test suite validates the source URL state, expected fixtures, generated outputs, route, field values, types, and omission behavior.

Validation results:

| Validation | Result |
|---|---:|
| Scenarios | 13 |
| Expected-output comparisons | 13 passed |
| Pytest checks | 79 passed |
| Pytest failures | 0 |
| Python compilation | Passed |

Executed commands:

```powershell
python -m pytest . -v
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
```

Pytest result:

```text
79 passed in 1.45s
```

Independent expected-versus-actual comparison:

```text
Expected files: 13
Passed: 13
Failed: 0
```

## 9. Limitations and Unverified Behavior

The following must not be inferred from this evidence:

1. Travel-mode behavior under Now. All four mode scenarios use Rush hour.
2. Explicit clearing or resetting of the destination.
3. Whether omitted values represent universal defaults across all user sessions.
4. Property-level commute eligibility or result-selection rules.
5. The routing provider or algorithm.
6. Behavior for combinations not represented in the captured scenarios.
7. Whether map bounds or zoom changes are caused exclusively by maximum travel time.

Map bounds and zoom were observed to vary across some maximum-travel-time captures. They are not included in the scoped commute URL-state output.

The separate API response contains commute-view bounds and polygon data, but this does not establish all map-rendering or property-eligibility behavior.

## 10. Privacy

Raw browser/network captures may contain account-specific identifiers and personal information.

Do not publish the original unredacted capture. Keep the original private and use a separately redacted copy for any shared evidence. Remove account identifiers, email addresses, session-related values, and other personal data before publication.

## 11. Implementation Boundary

This evidence documents observed Rent URL-state behavior only.

It does not authorize:

- Changes to `filter/functions/url_state_adapter.py`.
- Changes to Sale G8 F12 commute behavior.
- Changes to application UI or scraping workflows.
- Assumptions that Rent and Sale commute behavior are identical.

Any implementation change must be separately scoped, reviewed, and tested against the relevant evidence.

## 12. Final Status

**G9-RENT-COMMUTE-TIME-1.0 — VALIDATED**

- 13 source URL scenarios documented.
- 13 expected outputs defined.
- 13 actual outputs generated.
- 13 independent fixture comparisons passed.
- 79 pytest checks passed.
- Python compilation passed.

The captured evidence is complete for the scenarios listed above, subject to the limitations documented in this README.