

# G9-SOLD-BEDROOMS-1.0

**Status:** VALIDATED  
**Date:** 2026-12-27  
**Category:** Sold  
**Filter:** Bedrooms  
**Route:** `/homes/recently_sold/`

## 1. Purpose

This evidence set documents how Zillow represents the Bedrooms filter in the Sold property search URL.

It verifies the URL-state behavior for no minimum bedroom selection and minimum bedroom counts from 1+ through 5+.

The evidence is intended to serve as a reference for future application integration. It does not authorize changes to shared URL-building or application code.

## 2. Evidence Scope

The investigation covers:

- The Sold search route.
- The `beds` filter object.
- The `min` value for each selected bedroom threshold.
- Omission of `beds` when no minimum is selected.
- Exact JSON value types.
- Agreement between independently defined expected outputs and adapter-generated actual outputs.

Unrelated Zillow search state and shared default filters are excluded.

## 3. Scenario Inventory

| Scenario | Expected `filter_state` |
|---|---|
| `any` | `{}` |
| `1-plus` | `{"beds":{"min":1}}` |
| `2-plus` | `{"beds":{"min":2}}` |
| `3-plus` | `{"beds":{"min":3}}` |
| `4-plus` | `{"beds":{"min":4}}` |
| `5-plus` | `{"beds":{"min":5}}` |

All minimum bedroom values are JSON integers.

## 4. Observed URL-State Behavior

### No minimum selected

When the Bedrooms filter is set to Any, Zillow omits the `beds` property from `filterState`.

```json
{
  "route": "/homes/recently_sold/",
  "filter_state": {}
}
```

### Minimum bedroom selection

When a minimum bedroom threshold is selected, Zillow represents it using `beds.min`.

For example, selecting 3+ bedrooms produces:

```json
{
  "route": "/homes/recently_sold/",
  "filter_state": {
    "beds": {
      "min": 3
    }
  }
}
```

The same structure applies to 1+, 2+, 4+, and 5+, with the corresponding integer value.

## 5. Evidence Directory Structure

```text
bedrooms/
├── README.md
├── conftest.py
├── generate_outputs.py
├── test_fixture.py
├── any/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── 1-plus/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── 2-plus/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── 3-plus/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── 4-plus/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── 5-plus/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 6. Output Generation

The `generate_outputs.py` script uses the shared URL-state adapter:

```python
from filter.functions.url_state_adapter import extract_search_query_state
```

The generator:

1. Reads each scenario's `source_url.txt`.
2. Validates the HTTPS scheme and Zillow hostname.
3. Validates the expected Sold route.
4. Extracts the `searchQueryState`.
5. Validates the scenario's expected bedroom state.
6. Produces a scoped output containing only the route and relevant filter state.
7. Writes `fixture/actual_output.json` without overwriting existing populated outputs.

### Generation result

| Metric | Result |
|---|---:|
| Scenarios | 6 |
| Generated | 6 |
| Skipped | 0 |
| Failed | 0 |

## 7. Automated Validation

Tests are implemented in `test_fixture.py` and run from this evidence directory:

```powershell
python -m pytest . -v
```

The test suite checks:

- Scenario evidence files exist.
- Source URLs use the correct Sold route.
- Expected outputs match the independent evidence manifest.
- Actual outputs match expected outputs.
- Only the Bedrooms filter is included.
- The `any` scenario omits `beds`.
- Selected minimum bedroom values are integers and match their scenarios.

### Test result

**30 passed in 0.21s**

All six scenarios passed all five parametrized validation checks.

## 8. Findings

The observed Sold Bedrooms URL-state behavior is:

- No minimum selection is represented by omission of `beds`.
- A selected minimum is represented by `beds.min`.
- The minimum value is an integer.
- The route remains `/homes/recently_sold/` for all six tested scenarios.
- No additional bedroom-related keys were observed in the scoped filter state.

## 9. Implementation Boundary

This evidence establishes the observed Zillow URL-state behavior only.

It does not authorize:

- Changes to the shared URL-state adapter.
- Changes to the Sale or Rent filter implementations.
- Changes to application UI or search-profile management.
- Assumptions about untested bedroom values or other bedroom-related controls.

Any future implementation should use this evidence as its reference and retain the distinction between an omitted filter and an explicitly supplied value.

## 10. Final Status

**G9-SOLD-BEDROOMS-1.0 — VALIDATED**

All six scenarios have source URL evidence, independently defined expected outputs, adapter-generated actual outputs, and passing automated tests.

