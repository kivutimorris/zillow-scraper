# G9-SOLD-MORE-FILTERS-YEAR-BUILT-1.0

## 1. Evidence Overview

| Field | Value |
|---|---|
| Evidence ID | `G9-SOLD-MORE-FILTERS-YEAR-BUILT-1.0` |
| Category | Sold |
| Filter group | More Filters |
| Filter | Year Built |
| URL key | `built` |
| Zillow route | `/homes/recently_sold/` |
| Evidence scenarios | 3 |
| Test framework | pytest |
| Validation status | VALIDATED |
| Test result | 20 passed in 0.15s |

This evidence documents the URL-state behavior of Zillow's **Year Built** filter on the Sold properties search page.

The Year Built control accepts manually entered year values. It is treated as a free-entry field rather than a finite dropdown with predefined year options.

The evidence covers maximum-only, minimum-only, and combined minimum-and-maximum year constraints.

## 2. Scope

This evidence establishes:

1. The URL representation of a maximum Year Built constraint.
2. The URL representation of a minimum Year Built constraint.
3. The URL representation of combined minimum and maximum constraints.
4. The relationship between the Year Built UI filter and the `built` URL key.
5. The preservation of omitted bounds.
6. The adapter's ability to extract the observed state.
7. Agreement between independently defined expected outputs and generated actual outputs.

### Out of Scope

This evidence does not establish:

- A finite list of available Year Built options.
- Every possible year users can enter.
- Zillow's internal interpretation of every possible year value.
- Interactions with other filters.
- Live property-result accuracy.
- Changes to the shared URL-state adapter implementation.

## 3. Source Evidence

The evidence is based on three captured Zillow source URLs.

All three URLs use:

```text
https://www.zillow.com/homes/recently_sold/
```

The relevant URL-state key is:

```json
"built"
```

The extracted values are represented inside the URL's `searchQueryState.filterState` object.

## 4. Scenario Inventory

Exactly three scenarios are registered.

| Scenario | Minimum year | Maximum year | Expected state |
|---|---:|---:|---|
| `max-only` | Omitted | 2025 | `{"max": 2025}` |
| `min-only` | 2000 | Omitted | `{"min": 2000}` |
| `min-and-max` | 2020 | 2025 | `{"max": 2025, "min": 2020}` |

### 4.1 Maximum Only

Scenario directory:

```text
max-only/
```

Observed state:

```json
{
  "built": {
    "max": 2025
  }
}
```

Interpretation:

- The maximum year is 2025.
- No minimum year is present.
- The `min` key is omitted rather than represented as `null`, an empty string, or zero.

### 4.2 Minimum Only

Scenario directory:

```text
min-only/
```

Observed state:

```json
{
  "built": {
    "min": 2000
  }
}
```

Interpretation:

- The minimum year is 2000.
- No maximum year is present.
- The `max` key is omitted rather than represented as `null`, an empty string, or zero.

### 4.3 Minimum and Maximum

Scenario directory:

```text
min-and-max/
```

Observed state:

```json
{
  "built": {
    "max": 2025,
    "min": 2020
  }
}
```

Interpretation:

- The minimum year is 2020.
- The maximum year is 2025.
- Both bounds are present as integer values.

## 5. URL-State Findings

### 5.1 Canonical Route

All three scenarios use:

```text
/homes/recently_sold/
```

No route change was observed when entering minimum-only, maximum-only, or combined Year Built constraints.

### 5.2 URL Key

The Year Built filter is represented by:

```text
built
```

The key contains an object with one or both supported bounds:

```json
{
  "built": {
    "min": 2020,
    "max": 2025
  }
}
```

### 5.3 Bound Omission

The observed URL states establish that an unused bound is omitted.

| Scenario | `built.min` | `built.max` |
|---|---|---|
| Maximum only | Omitted | 2025 |
| Minimum only | 2000 | Omitted |
| Minimum and maximum | 2020 | 2025 |

The evidence does not represent missing bounds using:

- `null`
- `""`
- `0`
- An invented default year

### 5.4 Value Types

All observed bound values are JSON integers.

The evidence does not treat year values as strings or floating-point numbers.

## 6. Evidence Directory Structure

```text
year-built/
│
├── README.md
├── conftest.py
├── generate_outputs.py
├── test_fixture.py
│
├── max-only/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── min-only/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── min-and-max/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

Each scenario contains three evidence files:

| File | Purpose |
|---|---|
| `source_url.txt` | Original captured Zillow URL |
| `expected_output.json` | Independently defined expected state |
| `fixture/actual_output.json` | State extracted through the shared adapter |

The generator and test files are located at the evidence root.

## 7. Expected Output Format

All expected outputs follow this structure:

```json
{
  "filter_state": {
    "built": {
      "min": 2020,
      "max": 2025
    }
  },
  "route": "/homes/recently_sold/"
}
```

The `built` object contains only the bounds observed in the relevant scenario.

For example, the maximum-only expected output is:

```json
{
  "filter_state": {
    "built": {
      "max": 2025
    }
  },
  "route": "/homes/recently_sold/"
}
```

The minimum-only expected output is:

```json
{
  "filter_state": {
    "built": {
      "min": 2000
    }
  },
  "route": "/homes/recently_sold/"
}
```

## 8. Generator

The evidence generator is:

```text
generate_outputs.py
```

It uses the shared URL-state adapter:

```python
from filter.functions.url_state_adapter import (
    extract_search_query_state,
)
```

The generator uses an independent scenario manifest containing the three expected Year Built states.

### 8.1 Generator Responsibilities

The generator:

1. Loads the registered scenario definitions.
2. Reads each scenario's `source_url.txt`.
3. Validates the HTTPS scheme.
4. Validates the Zillow hostname.
5. Validates the expected Sold route.
6. Extracts the URL's search state using the shared adapter.
7. Scopes the extracted state to the `built` filter.
8. Validates that the `built` object contains only `min` and/or `max`.
9. Validates that bound values are integers.
10. Checks that a minimum does not exceed a maximum.
11. Compares extracted output with the independent expected manifest.
12. Writes expected and actual JSON outputs without silently replacing conflicting existing evidence.

### 8.2 Output Preservation

Existing populated outputs are not silently overwritten.

If an existing output conflicts with the independently defined expected state, the generator should report the discrepancy rather than replace the evidence automatically.

This keeps source observations, expected outputs, and actual adapter results independently auditable.

## 9. Test Suite

The test suite consists of:

```text
conftest.py
test_fixture.py
```

The independent manifest is registered in `conftest.py`.

The tests do not derive their expected Year Built values from the generated actual outputs.

### 9.1 Validation Coverage

| Test | Cases | Purpose |
|---|---:|---|
| Registered scenario count | 1 | Confirms exactly three registered scenarios |
| Scenario directory count | 1 | Confirms the three scenario directories exist |
| Source URL validation | 3 | Validates Zillow host, HTTPS, and Sold route |
| Expected output validation | 3 | Compares expected outputs against the independent manifest |
| Actual output validation | 3 | Compares actual outputs against expected outputs |
| Adapter validation | 3 | Compares adapter extraction against actual outputs |
| Integer bound validation | 3 | Validates the structure and types of `built` |
| Missing bound validation | 3 | Confirms absent bounds remain omitted |
| **Total** | **20** | |

Python-generated cache directories such as `__pycache__` are excluded from scenario-directory validation.

### 9.2 Test Execution

Run from the Year Built evidence directory:

```powershell
python -m pytest . -v
```

### 9.3 Confirmed Test Result

```text
collected 20 items

20 passed in 0.15s
```

**Validation result: PASS**

All 20 test cases passed.

## 10. Acceptance Criteria

| Requirement | Result |
|---|---|
| Exactly three registered scenarios | PASS |
| Correct Zillow host and HTTPS scheme | PASS |
| Correct Sold route | PASS |
| Independent expected manifest | PASS |
| Expected outputs match manifest | PASS |
| Actual outputs match expected outputs | PASS |
| Adapter extraction matches actual outputs | PASS |
| `built` contains only integer `min` and/or `max` | PASS |
| Missing bounds remain omitted | PASS |
| Complete fixture coverage | PASS |
| All pytest checks pass | PASS |

## 11. Limitations and Interpretation

This evidence records the observed URL-state behavior for three selected Year Built scenarios.

Because Year Built is a free-entry control, the three captured values do not define the complete set of possible user inputs.

The evidence confirms the representation of the captured values and the omission of unused bounds. It does not establish behavior for every possible year, invalid input, or every combination with other Zillow filters.

No shared adapter implementation was changed as part of this evidence exercise.

## 12. Final Status

**Evidence ID:** `G9-SOLD-MORE-FILTERS-YEAR-BUILT-1.0`

**Status:** VALIDATED

The Year Built evidence set contains three source scenarios, three independently defined expected outputs, and three adapter-generated actual outputs.

The shared adapter extraction agrees with the captured expected states, and the complete pytest suite passes:

```text
20 passed in 0.15s
```

This evidence is ready for repository publication and subsequent audit.

---

*End of evidence record.*