# Rent Home Size Filter Evidence

**Evidence ID:** `G9-RENT-HOME-SIZE-1.0`  
**Status:** VALIDATED  
**Category:** Rent  
**Filter:** Home Size  
**Zillow URL-state key:** `sqft`  
**Route:** `/homes/for_rent/`

## 1. Purpose

This directory contains captured Zillow URL-state evidence for the Rent Home Size filter.

The evidence verifies how Zillow represents:
- A minimum home-size value.
- A maximum home-size value.
- Both minimum and maximum values together.

The captured URL state is the source of truth. This evidence does not infer behavior from the visible UI or from other Zillow filters.

## 2. Evidence Summary

| Item | Result |
|---|---:|
| Captured scenarios | 3 |
| Source URLs | 3 |
| Expected outputs | 3 |
| Actual outputs | 3 |
| URL-state key | `sqft` |
| Confirmed bounds | `min`, `max` |
| Route | `/homes/for_rent/` |
| Tests passed | 27 |
| Tests failed | 0 |

## 3. Directory Structure

```text
home-size/
├── max-only/
│   ├── fixture/
│   │   └── actual_output.json
│   ├── expected_output.json
│   └── source_url.txt
├── min-and-max/
│   ├── fixture/
│   │   └── actual_output.json
│   ├── expected_output.json
│   └── source_url.txt
├── min-only/
│   ├── fixture/
│   │   └── actual_output.json
│   ├── expected_output.json
│   └── source_url.txt
├── conftest.py
├── generate_outputs.py
├── README.md
└── test_fixture.py
```

Each scenario contains:
- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — expected Home Size filter state.
- `fixture/actual_output.json` — generated, route-aware output.

## 4. Captured Scenarios

### 4.1 Minimum only

**Scenario:** `min-only`

Captured state:

```json
{
  "sqft": {
    "min": 1000
  }
}
```

The minimum bound is present with a numeric value of `1000`. The maximum bound is omitted.

### 4.2 Maximum only

**Scenario:** `max-only`

Captured state:

```json
{
  "sqft": {
    "max": 1000
  }
}
```

The maximum bound is present with a numeric value of `1000`. The minimum bound is omitted.

### 4.3 Minimum and maximum

**Scenario:** `min-and-max`

Captured state:

```json
{
  "sqft": {
    "max": 1000,
    "min": 500
  }
}
```

Both bounds are present:
- Minimum: `500`
- Maximum: `1000`

## 5. Confirmed URL-State Structure

The captured Zillow filter uses the following structure:

```json
{
  "filterState": {
    "sqft": {
      "min": 500,
      "max": 1000
    }
  }
}
```

Confirmed details:

| Property | Confirmed representation |
|---|---|
| Filter key | `sqft` |
| Minimum bound | `min` |
| Maximum bound | `max` |
| Bound values | JSON integers |
| Rent route | `/homes/for_rent/` |

The source URLs also contain shared Zillow state, including flags such as `fr`. The generated evidence intentionally scopes the output to the Home Size key and excludes unrelated shared state.

## 6. Expected and Actual Output Format

The expected output contains only the filter state:

```json
{
  "sqft": {
    "min": 500,
    "max": 1000
  }
}
```

The generated actual output includes the route:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "sqft": {
      "min": 500,
      "max": 1000
    }
  }
}
```

The actual output preserves numeric values and omits bounds that were not present in the captured URL.

## 7. Output Generator

`generate_outputs.py` uses:

```python
from filter.functions.url_state_adapter import extract_search_query_state
```

The generator:
1. Discovers scenario directories containing `source_url.txt`.
2. Reads and validates each captured URL.
3. Requires HTTPS and an allowed Zillow host.
4. Requires the `/homes/for_rent/` route.
5. Extracts the decoded `filterState`.
6. Requires the `sqft` key to contain a non-empty object.
7. Accepts only the captured `min` and `max` bounds.
8. Validates that bound values are positive integers and not booleans.
9. Compares the captured state with `expected_output.json`.
10. Writes `fixture/actual_output.json` atomically.
11. Preserves existing actual outputs rather than overwriting them.

The generator scopes output to the Home Size filter. It does not copy unrelated Zillow filter keys.

Run from this directory:

```powershell
python .\generate_outputs.py
```

Existing actual outputs are skipped to avoid silently replacing evidence.

## 8. Test Coverage

`test_fixture.py` validates the three scenarios using parameterized tests.

The tests cover:

- HTTPS and allowed Zillow host.
- Expected Rent route.
- Presence of the `sqft` key in the captured URL.
- Agreement between captured state and expected output.
- Expected-output structure.
- Valid `min` and `max` bounds.
- Positive integer values.
- Actual-output structure and route.
- Equality between actual and expected filter state.
- Preservation of numeric bound types.
- Exclusion of unrelated filter keys.

### Validation command

Run from the Home Size directory:

```powershell
python -m pytest . -v
```

### Latest test result

```text
collected 27 items

27 passed in 0.27s
```

**Result:** 27 passed, 0 failed.

## 9. Evidence Limitations

The following behaviors have not been established by the captured evidence:

- A no-selection/default Home Size baseline.
- Whether `min` and `max` can be combined with every other Rent filter.
- Behavior when minimum and maximum values are equal.
- Behavior when minimum exceeds maximum.
- Behavior for zero, negative, decimal, or non-numeric values.
- Any route transition caused by Home Size values.

No conclusions should be drawn about these cases without additional captured Zillow URLs and corresponding expected outputs.

## 10. Implementation Boundary

This evidence validates the captured Zillow URL-state representation for Rent Home Size.

It does not independently authorize:
- Changes to the shared URL-state adapter.
- Changes to the Sale or Sold filter implementations.
- Changes to application UI or scraping workflows.
- Assumptions about unobserved Zillow behavior.

Any application implementation should consume the confirmed `sqft` structure while preserving the distinction between omitted bounds and explicitly supplied values.

---

**Evidence ID:** `G9-RENT-HOME-SIZE-1.0`  
**Final status:** `VALIDATED`  
**Validation:** 27 tests passed, 0 failed.