# G9 Sold — More Filters: Lot Size Evidence

**Evidence ID:** `G9-SOLD-MORE-FILTERS-LOT-SIZE-1.0`  
**Version:** 1.0  
**Status:** VALIDATED  
**Date:** 2026-12-27

## 1. Purpose

This document records observed Zillow URL-state behavior for the **Lot Size** filter on the Sold properties search page.

The evidence establishes how Zillow serializes minimum and maximum lot-size selections into `searchQueryState.filterState`.

This is a URL-state evidence record. It does not authorize changes to the scraper implementation.

## 2. Source

**Source page:** Zillow Recently Sold  
**Route:** `/homes/recently_sold/`  
**Filter label:** Lot Size  
**URL-state key:** `lot`  
**Source HTML:** `docs/sold/html_snippets/more_filters.html`

The evidence uses independently captured Zillow source URLs stored in each scenario's `source_url.txt`.

## 3. Scenario inventory

A total of 33 scenarios are covered.

### 3.1 Max-only — 16 scenarios

| Scenario | Expected state |
|---|---|
| `1000` | `lot.max = 1000` |
| `2000` | `lot.max = 2000` |
| `3000` | `lot.max = 3000` |
| `4000` | `lot.max = 4000` |
| `5000` | `lot.max = 5000` |
| `7500` | `lot.max = 7500` |
| `1-4acre` | `lot.max = 10890` |
| `1-2acre` | `lot.max = 21780` |
| `1acre` | `lot.max = 43560` |
| `2acre` | `lot.max = 87120` |
| `5acre` | `lot.max = 217800` |
| `10acre` | `lot.max = 435600` |
| `20acre` | `lot.max = 871200` |
| `50acre` | `lot.max = 2178000` |
| `100acre` | `lot.max = 4356000` |
| `no-max` | `lot` omitted |

### 3.2 Min-only — 16 scenarios

| Scenario | Expected state |
|---|---|
| `1000` | `lot.min = 1000` |
| `2000` | `lot.min = 2000` |
| `3000` | `lot.min = 3000` |
| `4000` | `lot.min = 4000` |
| `5000` | `lot.min = 5000` |
| `7500` | `lot.min = 7500` |
| `1-4acre` | `lot.min = 10890` |
| `1-2acre` | `lot.min = 21780` |
| `1acre` | `lot.min = 43560` |
| `2acre` | `lot.min = 87120` |
| `5acre` | `lot.min = 217800` |
| `10acre` | `lot.min = 435600` |
| `20acre` | `lot.min = 871200` |
| `50acre` | `lot.min = 2178000` |
| `100acre` | `lot.min = 4356000` |
| `no-min` | `lot` omitted |

### 3.3 Combined minimum and maximum — 1 scenario

The `min-and-max` scenario records:

```json
{
  "filter_state": {
    "lot": {
      "max": 4356000,
      "min": 435600
    }
  },
  "route": "/homes/recently_sold/"
}
```

This represents a minimum of 10 acres and maximum of 100 acres.

## 4. Observed URL-state behavior

The filter uses the URL key `lot`.

- Maximum-only selections serialize as `lot.max`.
- Minimum-only selections serialize as `lot.min`.
- Combined selections serialize both `lot.min` and `lot.max`.
- Unbounded selections omit the entire `lot` key.
- Bound values are JSON integers.
- The route remains `/homes/recently_sold/` across all scenarios.

### 4.1 Acre conversion

The observed acre values use:

`1 acre = 43,560 square feet`

| Acre selection | Square feet |
|---|---:|
| ¼ acre | 10,890 |
| ½ acre | 21,780 |
| 1 acre | 43,560 |
| 2 acres | 87,120 |
| 5 acres | 217,800 |
| 10 acres | 435,600 |
| 20 acres | 871,200 |
| 50 acres | 2,178,000 |
| 100 acres | 4,356,000 |

## 5. Directory structure

```text
lot-size/
├── README.md
├── generate_outputs.py
├── conftest.py
├── test_fixture.py
├── max-only/
│   ├── 1000/
│   ├── 2000/
│   ├── 3000/
│   ├── 4000/
│   ├── 5000/
│   ├── 7500/
│   ├── 1-4acre/
│   ├── 1-2acre/
│   ├── 1acre/
│   ├── 2acre/
│   ├── 5acre/
│   ├── 10acre/
│   ├── 20acre/
│   ├── 50acre/
│   ├── 100acre/
│   └── no-max/
├── min-only/
│   ├── 1000/
│   ├── 2000/
│   ├── 3000/
│   ├── 4000/
│   ├── 5000/
│   ├── 7500/
│   ├── 1-4acre/
│   ├── 1-2acre/
│   ├── 1acre/
│   ├── 2acre/
│   ├── 5acre/
│   ├── 10acre/
│   ├── 20acre/
│   ├── 50acre/
│   ├── 100acre/
│   └── no-min/
└── min-and-max/
```

Each scenario contains:

```text
scenario/
├── source_url.txt
├── expected_output.json
└── fixture/
    └── actual_output.json
```

## 6. Output generation

`generate_outputs.py` uses the shared adapter:

```python
from filter.functions.url_state_adapter import (
    extract_search_query_state,
)
```

The generator:

1. Loads the independent scenario manifest.
2. Reads each scenario's existing `source_url.txt`.
3. Validates HTTPS, Zillow hostname, and the Recently Sold route.
4. Requires exactly one `searchQueryState` parameter.
5. Extracts the decoded state through the shared URL-state adapter.
6. Retains only the `lot` filter.
7. Validates that the filter contains only `min` and/or `max`.
8. Validates that bound values are integers.
9. Generates expected and actual outputs.
10. Preserves existing populated output files and reports mismatches rather than silently overwriting them.

The generator does not modify source URLs.

## 7. Automated tests

`test_fixture.py` validates:

- The manifest contains exactly 33 scenarios.
- The scenario directory inventory is complete.
- Source URLs exist and use HTTPS.
- Source URLs use the Zillow hostname.
- All URLs use `/homes/recently_sold/`.
- Each URL contains exactly one `searchQueryState`.
- Expected outputs match the independent manifest.
- Actual outputs match expected outputs.
- Adapter extraction matches the manifest.
- Lot-size bounds contain only `min` and/or `max`.
- Bound values are integers.
- Max-only and min-only states are correct.
- Unbounded scenarios omit `lot`.
- The combined scenario contains both bounds.

### Recorded test result

```text
237 passed in 3.95s
```

**Result:** All 237 tests passed.

## 8. Scope and limitations

This evidence documents observed URL serialization only.

It does not establish:

- The internal implementation of Zillow's lot-size filtering.
- Whether Zillow applies additional server-side constraints.
- The behavior of unrelated search filters.
- The behavior of other search categories such as Sale or Rent.

Unrelated `filterState` entries are intentionally excluded from this evidence.

## 9. Implementation boundary

This evidence is approved as a reference for future implementation work.

No shared adapter, filter implementation, application UI, or scraper workflow changes are authorized by this document alone.

Any implementation should preserve:

- The `lot` key.
- Integer values.
- The distinction between `min` and `max`.
- Omission of the filter when no bound is selected.
- The Recently Sold route.

## 10. Verification record

| Item | Result |
|---|---|
| Evidence scenarios | 33 |
| Max-only | 16 |
| Min-only | 16 |
| Min-and-max | 1 |
| Source URLs | 33 |
| Expected outputs | 33 |
| Actual outputs | 33 |
| Expected/actual mismatches | 0 |
| Automated tests | 237 passed |

**Evidence status: VALIDATED**

The published scenario outputs were remotely checked. All 33 expected and actual JSON outputs matched semantically and by Git blob hash.

---

**Evidence ID:** `G9-SOLD-MORE-FILTERS-LOT-SIZE-1.0`  
**Category:** G9 — Sold  
**Filter group:** More Filters  
**Filter:** Lot Size  
**Status:** VALIDATED  
