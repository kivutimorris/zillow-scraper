# G9-SOLD-COMMUTE-TIME-1.0

## Sold Commute Time — URL-State Evidence Record

**Category:** Sold  
**Zillow route:** `/homes/recently_sold/`  
**Evidence scope:** Commute destination, maximum travel time, time of day, and travel mode  
**Scenarios captured:** 13  
**Fixture validation:** 59 passed, 0 failed

---

## 1. Purpose

This evidence record documents the observed Zillow URL state for the Commute Time filter on the Sold property search page.

The objective is to establish a reproducible reference for:

- Commute destination selection.
- Maximum travel-time options.
- Time-of-day options.
- Travel-mode options.
- The location of commute coordinates in `searchQueryState`.
- Differences and overlaps between captured scenarios.

The record is based on the 13 original URL captures in this directory. The captures are preserved as originally collected.

## 2. Evidence structure

The evidence directory contains the following scenario groups:

```text
commute-time/
├── README.md
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── destination/
│   └── selected/
├── max-travel-time/
│   ├── any/
│   ├── 15-min/
│   ├── 30-min/
│   ├── 45-min/
│   └── 60-min/
├── time-of-day/
│   ├── now/
│   ├── off-peak/
│   └── rush-hour/
└── travel-mode/
    ├── bike/
    ├── drive/
    ├── transit/
    └── walk/
```

Each scenario directory contains:

- `source_url.txt` — original captured Zillow URL.
- `expected_output.json` — independently defined expected scoped URL state.
- `fixture/actual_output.json` — state extracted from the original URL using the shared adapter.

## 3. Common observed state

All 13 captures use the Sold route:

```text
/homes/recently_sold/
```

All captures contain the same commute destination:

```json
{
  "comDest": {
    "value": "35 Dollar Massage, E Ridge Rd, Rochester, NY"
  }
}
```

The coordinates are stored at the top level of `searchQueryState`, outside `filterState`:

```json
{
  "commuteLat": 43.20234,
  "commuteLng": -77.5671
}
```

### Relevant URL-state keys

| Key | Location | Observed purpose |
|---|---|---|
| `comDest` | `filterState` | Commute destination |
| `comMax` | `filterState` | Maximum travel time |
| `comTime` | `filterState` | Time-of-day selection |
| `comMode` | `filterState` | Travel mode |
| `commuteLat` | Top level | Destination latitude |
| `commuteLng` | Top level | Destination longitude |

## 4. The 13 observed scenarios

The following table records the scoped state observed in each original capture.

| Scenario | `comMax` | `comTime` | `comMode` |
|---|---:|---|---|
| Destination — Selected | `15` | Omitted | Omitted |
| Maximum — Any | Omitted | Omitted | Omitted |
| Maximum — 15 min | `15` | Omitted | Omitted |
| Maximum — 30 min | `30` | Omitted | Omitted |
| Maximum — 45 min | `45` | Omitted | Omitted |
| Maximum — 60 min | `60` | Omitted | Omitted |
| Time — Now | Omitted | Omitted | Omitted |
| Time — Off-peak | Omitted | `offPeak` | Omitted |
| Time — Rush-hour | Omitted | `rushHour` | Omitted |
| Mode — Bike | Omitted | `rushHour` | `biking` |
| Mode — Drive | Omitted | `rushHour` | Omitted |
| Mode — Transit | Omitted | `rushHour` | `transit` |
| Mode — Walk | Omitted | `rushHour` | `walking` |

Every scenario also contains the common `comDest` value and top-level coordinates documented above.

### 4.1 Maximum travel time

Observed values:

- Any: `comMax` omitted.
- 15 minutes: `comMax.value = 15`.
- 30 minutes: `comMax.value = 30`.
- 45 minutes: `comMax.value = 45`.
- 60 minutes: `comMax.value = 60`.

The destination-selected capture also contains `comMax.value = 15`.

### 4.2 Time of day

Observed values:

- Now: `comTime` omitted.
- Off-peak: `comTime.value = "offPeak"`.
- Rush-hour: `comTime.value = "rushHour"`.

### 4.3 Travel mode

Observed values:

| Mode | Captured value |
|---|---|
| Bike | `"biking"` |
| Drive | Omitted |
| Transit | `"transit"` |
| Walk | `"walking"` |

All four travel-mode captures contain:

```json
{
  "comTime": {
    "value": "rushHour"
  }
}
```

Drive therefore differs from the other three modes by the absence of `comMode`, not by the absence of `comTime`.

## 5. Important baseline differences

These observations must be preserved when implementing or testing the Sold Commute Time filter.

### 5.1 Destination selection overlaps with 15 minutes

The `destination/selected` capture contains:

```json
{
  "comMax": {
    "value": 15
  }
}
```

Its scoped state is identical to `max-travel-time/15-min`.

This overlap is an observed capture result. It must not be silently normalized into a destination-only state.

### 5.2 Any and Now use omitted keys

The captures for:

- `max-travel-time/any`
- `time-of-day/now`

do not contain their respective optional keys.

The evidence represents these states through key omission, not `null`, an empty string, or an invented default value.

### 5.3 All travel modes include Rush-hour

The Bike, Drive, Transit, and Walk captures all include:

```json
{
  "comTime": {
    "value": "rushHour"
  }
}
```

This means the captured travel-mode scenarios are not isolated mode-only states.

### 5.4 Drive omits `comMode`

The Drive capture contains `comDest` and `comTime`, but no `comMode`.

Do not invent a `"drive"` value. The evidence only establishes that the key is absent in this capture.

### 5.5 Coordinates are top-level values

`commuteLat` and `commuteLng` belong to the top level of `searchQueryState`, not inside `filterState`.

The extraction and expected-output structure must preserve this distinction.

## 6. Extraction method

Actual outputs are generated using the shared adapter:

```text
filter/functions/url_state_adapter.py
```

The extraction function is:

```python
extract_search_query_state(url)
```

The generator:

1. Reads each scenario's `source_url.txt`.
2. Validates the HTTPS Zillow URL and expected Sold route.
3. Extracts `searchQueryState` through the shared adapter.
4. Selects the four relevant commute filter keys:
   - `comDest`
   - `comMax`
   - `comTime`
   - `comMode`
5. Selects the two top-level coordinate keys:
   - `commuteLat`
   - `commuteLng`
6. Writes the scoped state to `fixture/actual_output.json`.

The actual-output structure is:

```json
{
  "route": "/homes/recently_sold/",
  "filter_state": {
    "comDest": {
      "value": "35 Dollar Massage, E Ridge Rd, Rochester, NY"
    },
    "comTime": {
      "value": "rushHour"
    }
  },
  "top_level": {
    "commuteLat": 43.20234,
    "commuteLng": -77.5671
  }
}
```

The example illustrates the Drive capture's relevant state. Other scenarios contain their own observed optional keys.

Unrelated URL-state values, including map bounds, map zoom, pagination, visibility, sorting, and unrelated property filters, are excluded from the scoped output.

## 7. Expected-output generation

`create_expected_outputs.py` defines the expected state for all 13 scenarios.

Expected outputs are based on the captured observations, not generated from the actual-output fixtures.

The generator protects existing populated expected files by skipping them rather than overwriting them.

This separation preserves the independent comparison between expected and actual results.

## 8. Fixture validation

Tests are implemented in:

```text
test_fixture.py
```

The test suite checks:

- Original source capture existence and basic URL validity.
- Expected-output existence and contents.
- Actual-output existence and structure.
- Exact expected-versus-actual JSON equality.
- Complete 13-scenario inventory.
- Consistent commute destination.
- Drive mode's omitted `comMode` and observed Rush-hour value.
- Rush-hour values in Bike, Transit, and Walk captures.
- Destination-selected and 15-minute state equivalence.
- Omitted optional values for Any and Now.
- Top-level coordinate placement.

### Validation result

```text
59 passed in 0.89s
```

**Final status: PASS — 59 passed, 0 failed.**

All 13 actual outputs matched their expected outputs exactly at the time of validation.

## 9. Evidence integrity

The original `source_url.txt` captures are retained unchanged.

The Drive discrepancy discovered during testing was resolved by correcting the expected output to match the original captured URL, which contains:

```json
{
  "comTime": {
    "value": "rushHour"
  }
}
```

The actual output was already correct. No source capture or actual-output fixture needed to be changed to resolve that discrepancy.

The evidence record deliberately distinguishes:

- What the original URLs demonstrate.
- What the extraction adapter returns.
- What the expected fixtures assert.
- What the tests have verified.

## 10. Scope and limitations

This evidence establishes the 13 captured Sold Commute Time URL states.

It does not establish:

- Every possible combination of commute filters.
- Whether omitted values are equivalent in all Zillow UI contexts.
- The complete internal behavior of Zillow's commute API.
- Whether the observed states remain unchanged after future Zillow updates.

Any additional behavior should be documented using new source captures and independently validated fixtures.

---

**Evidence ID:** `G9-SOLD-COMMUTE-TIME-1.0`  
**Category:** Sold  
**Route:** `/homes/recently_sold/`  
**Captured scenarios:** 13  
**Passing tests:** 59  
**Failing tests:** 0  
**Evidence status:** Fixture validation passed