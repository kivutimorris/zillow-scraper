

# G9 Sold — More Filters: Home Size Evidence

**Evidence ID:** `G9-SOLD-MORE-FILTERS-HOME-SIZE-1.0`  
**Status:** VALIDATED  
**Date:** 2026-12-27  
**Category:** Sold  
**Filter:** Home Size  
**URL route:** `/homes/recently_sold/`  
**URL state key:** `sqft`

## 1. Purpose

This evidence records how Zillow serializes the **Home Size** filter into the URL for Sold property searches.

The investigation covers:

- Maximum-only square-footage selections.
- Minimum-only square-footage selections.
- A combined minimum-and-maximum selection.
- Unbounded maximum and minimum scenarios.

The purpose is to establish independently verifiable URL-state behavior before implementing or modifying the corresponding application filter.

## 2. Source Evidence

The source of truth for this investigation is the collection of Zillow URLs saved in the individual scenario folders.

Each scenario contains:

```text
source_url.txt
expected_output.json
fixture/
    actual_output.json
```

The source URLs were retained as the original evidence inputs.

All observed URLs use:

```text
https://www.zillow.com/homes/recently_sold/
```

The URL-state adapter used for extraction is:

```text
filter/functions/url_state_adapter.py
```

The adapter function is:

```python
extract_search_query_state(url)
```

It extracts the decoded `searchQueryState` object. The route is obtained separately from the URL path.

## 3. Scenario Inventory

There are **33 scenarios** across three groups.

### 3.1 Maximum-only scenarios

Location:

```text
max-only/
```

| Scenario | Expected URL state |
|---|---|
| `500` | `sqft.max = 500` |
| `750` | `sqft.max = 750` |
| `1000` | `sqft.max = 1000` |
| `1250` | `sqft.max = 1250` |
| `1500` | `sqft.max = 1500` |
| `1750` | `sqft.max = 1750` |
| `2000` | `sqft.max = 2000` |
| `2250` | `sqft.max = 2250` |
| `2500` | `sqft.max = 2500` |
| `2750` | `sqft.max = 2750` |
| `3000` | `sqft.max = 3000` |
| `3500` | `sqft.max = 3500` |
| `4000` | `sqft.max = 4000` |
| `5000` | `sqft.max = 5000` |
| `7500` | `sqft.max = 7500` |
| `no-max` | `sqft` omitted |

**Total: 16 scenarios**

### 3.2 Minimum-only scenarios

Location:

```text
min-only/
```

| Scenario | Expected URL state |
|---|---|
| `500` | `sqft.min = 500` |
| `750` | `sqft.min = 750` |
| `1000` | `sqft.min = 1000` |
| `1250` | `sqft.min = 1250` |
| `1500` | `sqft.min = 1500` |
| `1750` | `sqft.min = 1750` |
| `2000` | `sqft.min = 2000` |
| `2250` | `sqft.min = 2250` |
| `2500` | `sqft.min = 2500` |
| `2750` | `sqft.min = 2750` |
| `3000` | `sqft.min = 3000` |
| `3500` | `sqft.min = 3500` |
| `4000` | `sqft.min = 4000` |
| `5000` | `sqft.min = 5000` |
| `7500` | `sqft.min = 7500` |
| `no-min` | `sqft` omitted |

**Total: 16 scenarios**

### 3.3 Minimum-and-maximum scenario

Location:

```text
min-and-max/
```

| Scenario | Expected URL state |
|---|---|
| `min-and-max` | `sqft.min = 2250`, `sqft.max = 7500` |

**Total: 1 scenario**

## 4. Observed URL-State Behavior

### 4.1 Maximum-only selection

When only a maximum Home Size value is selected, Zillow serializes the value under `sqft.max`.

Example:

```json
{
  "filter_state": {
    "sqft": {
      "max": 2500
    }
  },
  "route": "/homes/recently_sold/"
}
```

### 4.2 Minimum-only selection

When only a minimum Home Size value is selected, Zillow serializes the value under `sqft.min`.

Example:

```json
{
  "filter_state": {
    "sqft": {
      "min": 2500
    }
  },
  "route": "/homes/recently_sold/"
}
```

### 4.3 Minimum-and-maximum selection

When both bounds are selected, Zillow serializes both values inside the same `sqft` object.

Observed state:

```json
{
  "filter_state": {
    "sqft": {
      "min": 2250,
      "max": 7500
    }
  },
  "route": "/homes/recently_sold/"
}
```

### 4.4 Unbounded selections

The following scenarios were observed:

- `max-only/no-max`
- `min-only/no-min`

In both cases, the `sqft` key is omitted entirely.

Example:

```json
{
  "filter_state": {},
  "route": "/homes/recently_sold/"
}
```

The evidence does not represent an unbounded selection using `null`, an empty object, or a fabricated numeric boundary.

## 5. Consolidated Findings

| User selection | URL-state representation |
|---|---|
| Maximum only | `sqft.max` |
| Minimum only | `sqft.min` |
| Minimum and maximum | `sqft.min` and `sqft.max` |
| No maximum | `sqft` omitted |
| No minimum | `sqft` omitted |

Additional observations:

1. The URL-state key is `sqft`.
2. Minimum and maximum values are serialized as integers.
3. The route remains `/homes/recently_sold/` across all scenarios.
4. The absence of a bound is represented by omission.
5. Other unrelated URL filter-state values are outside this evidence scope.

## 6. Generator

The evidence folder contains:

```text
generate_outputs.py
```

The generator uses the shared URL-state adapter to extract actual URL state from each scenario's `source_url.txt`.

### Generator responsibilities

- Discover and validate all 33 scenarios.
- Validate HTTPS URLs.
- Validate the Zillow hostname.
- Validate the expected Sold route.
- Require exactly one `searchQueryState` parameter.
- Extract URL state through the shared adapter.
- Scope extracted state to the `sqft` key.
- Validate minimum and maximum bounds.
- Validate that serialized bounds are integers.
- Generate expected and actual JSON outputs.
- Use atomic file writes.
- Preserve existing non-empty output files.

Expected outputs are defined by the scenario manifest rather than copied from adapter results.

This keeps expected behavior independent of the actual-output extraction process.

## 7. Test Suite

The evidence folder contains:

```text
conftest.py
test_fixture.py
```

The tests validate:

- The manifest contains exactly 33 scenarios.
- All expected scenario names are present.
- Maximum-only values are correct.
- Minimum-only values are correct.
- The combined scenario contains both bounds.
- Unbounded scenarios omit `sqft`.
- Source URL files exist and are valid.
- Each source URL contains exactly one `searchQueryState`.
- Expected output files exist and match the manifest.
- Actual output files exist and match expected output.
- Shared adapter extraction matches expected state.
- All serialized bounds are integers.
- All actual outputs use the expected Sold route.

### Test execution

Run from this evidence folder:

```powershell
python -m pytest . -v
```

### Validation result

```text
collected 237 items

237 passed in 3.95s
```

<escape>**Final result: 237 passed, 0 failed.**</escape>

## 8. Evidence Integrity Rules

The following rules apply to this evidence:

1. `source_url.txt` is the original URL evidence and must be preserved.
2. Expected outputs must remain independently defined by the manifest.
3. Actual outputs must come from the shared URL-state adapter.
4. Existing populated output files must not be silently overwritten.
5. Omitted keys must remain omitted.
6. JSON integer values must not be converted to strings or floats.
7. Unrelated filter-state keys must not be included in the scoped Home Size comparison.
8. All scenarios must retain the observed Sold route.

## 9. Limitations

This evidence establishes URL serialization behavior for the recorded scenarios.

It does not establish:

- Behavior for values not included in the recorded scenarios.
- Behavior for arbitrary manually entered square-footage values.
- Interaction behavior with every other Zillow filter.
- Whether Zillow's URL behavior will remain unchanged in future releases.
- The application implementation or UI behavior of the Home Size filter.

These questions require separate evidence.

## 10. Implementation Boundary

This evidence is intended to serve as a reference for future Sold Home Size filter implementation.

The observed serialization contract is:

```python
# Maximum-only
{"sqft": {"max": 2500}}

# Minimum-only
{"sqft": {"min": 2500}}

# Minimum-and-maximum
{"sqft": {"min": 2250, "max": 7500}}

# Unbounded
{}
```

The implementation should preserve the distinction between:

- A selected minimum.
- A selected maximum.
- Both selected bounds.
- No selected bounds.

No changes to shared application code are authorized by this evidence document alone.

## 11. Final Status

<escape>**Evidence ID:** `G9-SOLD-MORE-FILTERS-HOME-SIZE-1.0`</escape>

**Status:** VALIDATED

**Scenarios:** 33

**Automated tests:** 237 passed

**Route:** `/homes/recently_sold/`

**URL-state key:** `sqft`

The Home Size URL-state evidence has passed its automated fixture validation and is ready for documentation and repository review.

