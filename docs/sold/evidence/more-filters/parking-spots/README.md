# G9 Sold — More Filters: Parking Spots Evidence

**Evidence ID:** `G9-SOLD-MORE-FILTERS-PARKING-SPOTS-1.0`  
**Status:** VALIDATED  
**Date:** 2026-12-27  
**Category:** Sold  
**Filter Group:** More Filters  
**Filter:** Parking spots  
**Evidence Type:** Zillow URL-state observation and adapter fixture validation

---

## 1. Purpose

This evidence documents how Zillow's **Parking spots** filter is represented in the URL state for Sold property searches.

The objective is to establish the observed URL behavior for:

- Any
- 1+
- 2+
- 3+
- 4+

The evidence uses independently defined expected outputs, adapter-generated actual outputs, and automated fixture tests.

This is a documentation and validation exercise. It does not authorize changes to the production scraping workflow or shared filter implementation.

## 2. Source Evidence

**Source HTML:**

`docs/sold/html_snippets/more_filters.html`

The source HTML identifies the following control:

| Attribute | Observed value |
|---|---|
| Label | Parking spots |
| Element | `select` |
| HTML ID | `parkingSpots` |
| Available options | Any, 1+, 2+, 3+, 4+ |

A separate control, **Must have garage**, uses HTML ID `hasGarage`.

The garage control is outside the scope of this evidence and is documented separately.

## 3. Evidence Scope

This evidence covers only:

- URL route: `/homes/recently_sold/`
- URL-state filter key: `parks`
- Minimum parking-space values: 1, 2, 3, and 4
- Omission of `parks` when Any is selected

The following are explicitly excluded:

- Garage filter key `gar`
- Other property filters
- Property details extraction
- Search execution behavior
- Production scraping workflow changes

Unrelated URL-state values are not included in the expected or actual output fixtures.

## 4. Scenario Inventory

Five scenarios were captured and validated.

| Scenario | UI selection | Expected URL-state behavior |
|---|---|---|
| `any` | Any | `parks` omitted |
| `1-plus` | 1+ | `parks.min = 1` |
| `2-plus` | 2+ | `parks.min = 2` |
| `3-plus` | 3+ | `parks.min = 3` |
| `4-plus` | 4+ | `parks.min = 4` |

All five captured URLs use:

`https://www.zillow.com/homes/recently_sold/`

## 5. Observed URL-State Behavior

### 5.1 Any

When Parking spots is set to Any, Zillow omits the `parks` key from `filterState`.

Expected scoped output:

```json
{
  "filter_state": {},
  "route": "/homes/recently_sold/"
}
```

### 5.2 Minimum Parking Spaces

When a minimum parking-space selection is made, Zillow represents it using the `parks` key and a nested `min` integer.

For example, selecting 2+ produces:

```json
{
  "parks": {
    "min": 2
  }
}
```

The same structure applies to 1+, 3+, and 4+.

### 5.3 Consolidated State Matrix

| Selection | `parks` state |
|---|---|
| Any | Omitted |
| 1+ | `{"min": 1}` |
| 2+ | `{"min": 2}` |
| 3+ | `{"min": 3}` |
| 4+ | `{"min": 4}` |

The observed minimum values are integers, not strings or floating-point values.

## 6. Expected Output Format

Each scenario has an independently defined `expected_output.json`.

Example for `2-plus`:

```json
{
  "filter_state": {
    "parks": {
      "min": 2
    }
  },
  "route": "/homes/recently_sold/"
}
```

The Any scenario uses an empty `filter_state` object.

Expected outputs are defined by the evidence manifest in `generate_outputs.py`, rather than being copied from adapter-generated actual outputs.

## 7. Actual Output Format

Each scenario also has:

`fixture/actual_output.json`

Actual outputs are generated using:

`filter.functions.url_state_adapter.extract_search_query_state`

The generator:

1. Reads the scenario's captured `source_url.txt`.
2. Validates the source URL.
3. Calls the shared URL-state adapter.
4. Reads the decoded `searchQueryState`.
5. Extracts only the `parks` key when present.
6. Records the URL route separately.
7. Compares the extracted result with the independent expected manifest.
8. Writes the actual fixture if the output does not already exist.

The resulting actual output must match the expected output exactly.

## 8. Generator Validation Rules

`generate_outputs.py` enforces the following checks:

- Source URL must exist.
- Source URL must not be empty.
- URL scheme must be HTTPS.
- URL hostname must be `zillow.com` or `www.zillow.com`.
- URL route must equal `/homes/recently_sold/`.
- Exactly one `searchQueryState` query parameter must exist.
- The adapter must return a dictionary.
- `searchQueryState.filterState` must be a dictionary.
- Only the `parks` filter key is extracted.
- Actual adapter output must match the independent expected manifest.

### 8.1 File Preservation

The generator uses atomic JSON writes.

Existing non-empty expected and actual output files are skipped rather than overwritten.

This protects previously generated evidence and allows the generator to be run again safely.

## 9. Test Coverage

Automated tests are implemented in:

- `conftest.py`
- `test_fixture.py`

The tests cover:

| Test area | Validation |
|---|---|
| Source URL | Existence and URL validity |
| Expected output | File existence |
| Actual output | File existence |
| Expected manifest | Exact match with independently defined expectations |
| Adapter output | Actual fixture matches adapter extraction |
| Expected vs actual | Exact JSON equality |
| Route | Correct Sold route |
| Filter scope | Only `parks` is permitted |
| Minimum value | Correct scenario-specific integer |
| Any selection | `parks` must be omitted |
| Scenario inventory | Exactly five registered scenarios |
| Garage separation | `gar` must not appear |

The tests also verify exact Python integer types, preventing Boolean values from being accepted as integers.

## 10. Test Execution

Run from this directory:

`docs/sold/evidence/more-filters/parking-spots/`

### Python compilation

```powershell
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
```

**Result:** Passed.

### Generate outputs

```powershell
python .\generate_outputs.py
```

Observed execution summary:

```text
PROCESSED: any
PROCESSED: 1-plus
PROCESSED: 2-plus
PROCESSED: 3-plus
PROCESSED: 4-plus

Scenarios:          5
Expected generated: 5
Expected skipped:   0
Actual generated:   5
Actual skipped:     0
Failed:             0
```

### Run automated tests

```powershell
python -m pytest . -v
```

Observed result:

```text
collected 48 items

48 passed in 0.22s
```

**Final test result: 48 passed, 0 failed.**

## 11. Directory Structure

```text
parking-spots/
│
├── README.md
├── generate_outputs.py
├── conftest.py
├── test_fixture.py
│
├── any/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── 1-plus/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── 2-plus/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── 3-plus/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── 4-plus/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 12. Findings and Conclusions

The captured evidence establishes the following:

1. Zillow represents the Parking spots filter using the URL-state key `parks`.
2. The selected minimum number of parking spaces is represented by `parks.min`.
3. The observed minimum values are integers: 1, 2, 3, and 4.
4. The Any selection is represented by omission of the `parks` key.
5. All five scenarios retain the Sold route `/homes/recently_sold/`.
6. The adapter-generated actual outputs match the independently defined expected outputs.
7. The separate garage filter is excluded from this evidence.

## 13. Implementation Boundary

This evidence establishes the observed URL-state contract for Parking spots.

It does not independently establish how Zillow interprets parking spaces in property records, whether a property has a garage, or how the production scraper should apply the filter.

The separate **Must have garage** control must be investigated and validated under:

`docs/sold/evidence/more-filters/garage/`

No production filter implementation changes are authorized by this evidence document.

---

**Evidence ID:** `G9-SOLD-MORE-FILTERS-PARKING-SPOTS-1.0`  
**Status:** VALIDATED  
**Scenarios:** 5  
**Automated tests:** 48 passed  
**Failures:** 0