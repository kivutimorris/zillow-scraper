# G9-SOLD-SOLD-IN-LAST-1.0

## Evidence: Sold in Last

**Category:** Sold  
**Filter:** Sold in last  
**Route:** `/homes/recently_sold/`  
**Filter key:** `doz`  
**Status:** Evidence captured and fixture tests passed

## 1. Objective

Document how Zillow represents the Sold in Last filter in the URL state for the Sold property category.

The evidence covers the available time-range selections, including the default Any state, and records the corresponding `searchQueryState.filterState` representation.

## 2. Scenario inventory and observed mappings

Ten scenarios were captured using Zillow source URLs.

| # | Scenario | Observed `doz.value` |
|---:|---|---|
| 1 | Any | Key omitted |
| 2 | 1 day | `"1"` |
| 3 | 7 days | `"7"` |
| 4 | 14 days | `"14"` |
| 5 | 30 days | `"30"` |
| 6 | 90 days | `"90"` |
| 7 | 6 months | `"6m"` |
| 8 | 12 months | `"12m"` |
| 9 | 24 months | `"24m"` |
| 10 | 36 months | `"36m"` |

### Important observation

The Any state does not contain a `doz` entry. It is represented by omission, not by a null value, an empty string, or an explicit default value.

For selected time ranges, the filter is represented as a string-valued `value` inside the `doz` object.

Example for 30 days:

```json
{
  "doz": {
    "value": "30"
  }
}
```

Example for Any:

```json
{}
```

## 3. Evidence directory structure

Each scenario has its own directory containing the original captured URL, the independently defined expected output, and the adapter-derived actual output.

```text
sold-in-last/
├── README.md
├── test_fixture.py
├── any/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── 1-day/
├── 7-days/
├── 14-days/
├── 30-days/
├── 90-days/
├── 6-months/
├── 12-months/
├── 24-months/
└── 36-months/
```

The remaining scenario directories follow the same file structure as `any`.

## 4. Expected output format

Each expected output contains only the Sold route and the scoped filter state.

Example for 6 months:

```json
{
  "route": "/homes/recently_sold/",
  "filter_state": {
    "doz": {
      "value": "6m"
    }
  }
}
```

For Any:

```json
{
  "route": "/homes/recently_sold/",
  "filter_state": {}
}
```

Unrelated URL state, such as sorting, map settings, pagination, and other Sold filters, is excluded from these scoped outputs.

## 5. Extraction and validation approach

The shared URL-state adapter is used to decode Zillow's `searchQueryState`:

```python
from filter.functions.url_state_adapter import (
    extract_search_query_state,
)

state = extract_search_query_state(url)
```

The evidence validation process:

1. Reads each original URL from its scenario's `source_url.txt`.
2. Confirms that the URL uses HTTPS, the `www.zillow.com` host, and the `/homes/recently_sold/` route.
3. Confirms that exactly one `searchQueryState` query parameter is present.
4. Uses `extract_search_query_state(url)` to decode the URL state.
5. Reads `filterState` and isolates the `doz` entry.
6. Compares the adapter-extracted filter state against the independently documented scenario mapping.
7. Checks each expected output against its scenario definition.
8. Compares each existing `fixture/actual_output.json` against its corresponding expected output.
9. Verifies that actual outputs contain no unrelated filter keys and that selected `doz.value` values are strings.

The actual output files are preserved. This evidence record does not require regenerating or overwriting them.

## 6. Test results

**Command executed:**

```powershell
python -m pytest .\test_fixture.py -v
```

**Result reported:**

```text
100 passed in 0.77s
```

All 100 checks passed.

The tests cover source-file availability, URL structure, adapter extraction, expected scenario mappings, actual-output availability, expected-versus-actual equality, scoped filter keys, and value types.

## 7. Findings and implementation notes

- The Sold in Last filter uses the `doz` key.
- The observed values are strings, including the month-based values.
- The Any state is represented by the absence of `doz`.
- The observed route remains `/homes/recently_sold/` across all ten scenarios.
- Only the `doz` filter is included in this evidence record; unrelated URL state is intentionally excluded.
- These observations should be preserved when implementing the Sold category filter.

## 8. Evidence status

**Evidence ID:** `G9-SOLD-SOLD-IN-LAST-1.0`

**Scenarios captured:** 10  
**Expected outputs:** 10  
**Actual outputs:** 10  
**Reported test result:** 100 passed  
**Status:** Complete — fixture validation passed