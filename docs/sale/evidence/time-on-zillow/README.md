# Sale — Time on Zillow Evidence

## 1. Overview

This evidence documents how Zillow represents the **Time on Zillow** filter in the Sale search URL state.

The purpose is to establish the observed URL-state behavior for every available option, including the default Any selection, and verify that the shared URL-state adapter extracts each state correctly.

- Filter: Time on Zillow
- Zillow control ID: `doz`
- Control type: HTML `select`
- Search category: Sale
- Route: `/homes/for_sale/`
- HTML evidence: `docs/sale/html_snippets/time_on_zillow.html`

## 2. HTML Evidence

The captured HTML identifies the filter as:

- Label: `Time on Zillow`
- Element: `select`
- Element ID: `doz`
- Accessible label: `Time on Zillow`

Observed options:

| Display label | HTML option value |
| --- | --- |
| Any | `any` |
| 1 day | `1` |
| 7 days | `7` |
| 14 days | `14` |
| 30 days | `30` |
| 90 days | `90` |
| 6 months | `6m` |
| 12 months | `12m` |
| 24 months | `24m` |
| 36 months | `36m` |

## 3. Evidence Scenarios

Ten source URL scenarios were captured.

| Scenario | Expected `doz` state |
| --- | --- |
| `any` | Omitted |
| `1-day` | `{"value": "1"}` |
| `7-days` | `{"value": "7"}` |
| `14-days` | `{"value": "14"}` |
| `30-days` | `{"value": "30"}` |
| `90-days` | `{"value": "90"}` |
| `6-months` | `{"value": "6m"}` |
| `12-months` | `{"value": "12m"}` |
| `24-months` | `{"value": "24m"}` |
| `36-months` | `{"value": "36m"}` |

Each scenario contains:

- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — independently established expected URL-state output.
- `actual_output.json` — output generated using the shared URL-state adapter.

## 4. Observed URL-State Behavior

### 4.1 Any selection

When Time on Zillow is set to Any, Zillow omits the `doz` property from `filterState`.

Example:

```json
{
  "filterState": {
    "sort": {
      "value": "globalrelevanceex"
    }
  }
}
```

The absence of `doz` is intentional.

It must not be represented as:

- `null`
- `""`
- `"any"`
- An empty object

### 4.2 Specific time selections

For all nine non-default selections, Zillow includes `doz` inside `filterState`.

Example — 1 day:

```json
{
  "filterState": {
    "sort": {
      "value": "globalrelevanceex"
    },
    "doz": {
      "value": "1"
    }
  }
}
```

The values are strings, including the month-based values (`6m`, `12m`, `24m`, and `36m`).

### 4.3 Route behavior

All ten scenarios use the Sale route:

`/homes/for_sale/`

The 36-month scenario's captured source URL uses `http://zillow.com`, while the other scenarios use `https://www.zillow.com`. This difference does not change the extracted route or filter-state result.

## 5. Shared URL-State Fields

The captured scenarios also contain common search-state fields:

- `pagination`
- `isMapVisible`
- `mapBounds`
- `mapZoom`
- `usersSearchTerm`
- `filterState`
- `isListVisible`
- `listPriceActive`

The time filter is represented inside `filterState` under the key `doz`.

## 6. Test Coverage

The fixture test suite validates the scenario evidence and adapter output.

Coverage includes:

- Presence of all scenario source files.
- Presence and validity of expected JSON files.
- Presence and validity of actual JSON files.
- Expected-versus-actual output comparison.
- Correct Sale route.
- Correct `doz` values for all nine specific selections.
- Correct omission of `doz` for Any.
- Preservation of string value types.

### Test result

```plaintext
101 passed, 1 skipped in 2.64s
```

The test suite completed successfully. One test was skipped.

## 7. Conclusion

The Sale Time on Zillow filter has nine explicit time selections and one default Any selection.

The observed URL-state behavior is:

- Specific selections are stored under `filterState.doz.value`.
- All explicit values are strings.
- Any is represented by omitting the `doz` key entirely.
- The filter does not change the Sale route.

The shared URL-state adapter successfully reproduces the captured expected outputs across the ten scenarios.

**Evidence status: COMPLETE**