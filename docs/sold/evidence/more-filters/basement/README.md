# G9-SOLD-MORE-FILTERS-BASEMENT-1.0

## Basement Filter URL-State Evidence

**Category:** Sold  
**Filter group:** More Filters  
**Filter:** Basement  
**Route:** `/homes/recently_sold/`  
**Status:** VALIDATED  
**Latest test result:** `57 passed in 0.95s`

---

## 1. Purpose

This evidence documents how Zillow's Basement filter is represented in the URL when searching recently sold properties.

The evidence covers:

- The default unchecked state.
- Finished basement selection.
- Unfinished basement selection.
- Simultaneous selection of Finished and Unfinished.
- The relationship between the parent checkbox and its child options.
- The URL-state keys and their Boolean values.
- Expected-versus-actual output validation.

The purpose is to establish a reproducible reference for the Sold filter implementation.

## 2. Source Evidence

**HTML source:**

`docs/sold/html_snippets/basement.html`

The HTML identifies the following controls:

| Control | HTML ID | URL key |
|---|---|---|
| Has basement | `basementFilters` | `hbas` |
| Finished | `basementFilters-subcategory_isBasementFinished` | `basf` |
| Unfinished | `basementFilters-subcategory_isBasementUnfinished` | `basu` |

The parent checkbox is unchecked by default.

Checking **Has basement** reveals the two child options:

- Finished
- Unfinished

The child options are independent checkboxes. Both can be selected simultaneously.

The HTML establishes the control labels and structure. Captured Zillow URLs establish the URL-state behavior.

## 3. URL-State Findings

All four scenarios use:

`/homes/recently_sold/`

The relevant URL-state keys are:

| Key | Meaning | Selected representation |
|---|---|---|
| `hbas` | Has basement | `{"value": true}` |
| `basf` | Finished | `{"value": true}` |
| `basu` | Unfinished | `{"value": true}` |

### 3.1 Default unchecked

When Has basement is unchecked:

- `hbas` is omitted.
- `basf` is omitted.
- `basu` is omitted.

Expected basement state:

```json
{}
```

This is the observed default state. It is not a separate parent-only selection.

### 3.2 Finished

When Has basement and Finished are selected:

```json
{
  "hbas": {
    "value": true
  },
  "basf": {
    "value": true
  }
}
```

`basu` is omitted.

### 3.3 Unfinished

When Has basement and Unfinished are selected:

```json
{
  "hbas": {
    "value": true
  },
  "basu": {
    "value": true
  }
}
```

`basf` is omitted.

### 3.4 Finished and Unfinished

When both child options are selected:

```json
{
  "hbas": {
    "value": true
  },
  "basf": {
    "value": true
  },
  "basu": {
    "value": true
  }
}
```

This confirms that Finished and Unfinished can both be selected.

## 4. Scenario Inventory

Four scenarios are registered in the independent test manifest.

| Scenario | `hbas` | `basf` | `basu` |
|---|---|---|---|
| `default-unchecked` | Omitted | Omitted | Omitted |
| `finished` | `true` | `true` | Omitted |
| `unfinished` | `true` | Omitted | `true` |
| `finished-and-unfinished` | `true` | `true` | `true` |

All scenarios use the Sold route:

`/homes/recently_sold/`

The captured URLs also contain a shared `built` filter state:

```json
{
  "max": 2025,
  "min": 2020
}
```

This state is outside the scope of this evidence. The generator extracts only the Basement keys and intentionally excludes `built` and unrelated geographic state.

## 5. Expected Output Structure

Each scenario has an independently defined expected output.

Example:

```json
{
  "route": "/homes/recently_sold/",
  "basement": {
    "hbas": {
      "value": true
    },
    "basf": {
      "value": true
    }
  }
}
```

The `default-unchecked` scenario has an empty `basement` object:

```json
{
  "route": "/homes/recently_sold/",
  "basement": {}
}
```

Expected outputs are generated from the independent scenario manifest, not copied from actual adapter output.

## 6. Actual Output Generation

`generate_outputs.py` extracts the relevant state from each captured Zillow URL using:

`filter.functions.url_state_adapter.extract_search_query_state`

The generator:

1. Reads each scenario's `source_url.txt`.
2. Validates HTTPS and the Zillow hostname.
3. Checks the expected Sold route.
4. Requires exactly one `searchQueryState` parameter.
5. Extracts the decoded search state.
6. Retains only `hbas`, `basf`, and `basu`.
7. Compares the extracted state against the independent scenario manifest.
8. Writes `fixture/actual_output.json`.
9. Preserves existing populated outputs unless `--overwrite` is explicitly supplied.

Writes use a temporary file followed by replacement to avoid partially written output files.

The generator does not create or modify expected outputs.

## 7. Expected Output Generation

`generate_expected_outputs.py` creates each scenario's `expected_output.json` from the independent `SCENARIOS` manifest in `conftest.py`.

It:

- Uses the registered scenario definitions.
- Includes the expected route.
- Includes only the Basement state.
- Preserves omitted keys.
- Skips existing expected files unless `--overwrite` is explicitly supplied.
- Writes files atomically.

This keeps expected values independent from the URL adapter's actual output.

## 8. Test Coverage

The test suite validates the evidence files and their consistency.

The latest local validation result is:

```text
57 passed in 0.95s
```

The suite covers:

| Validation area | Coverage |
|---|---|
| Scenario directory inventory | Exactly four registered scenarios |
| Source URL files | All four scenarios |
| Expected output files | All four scenarios |
| Actual output files | All four scenarios |
| JSON validity | Expected and actual outputs |
| Expected output versus manifest | All four scenarios |
| Actual output versus manifest | All four scenarios |
| Expected versus actual output | All four scenarios |
| Route validation | Expected and actual outputs |
| Basement key scope | Expected and actual outputs |
| Boolean value validation | Expected and actual outputs |

The directory inventory excludes the known Python and pytest cache directories:

- `__pycache__`
- `.pytest_cache`

Other unexpected scenario directories remain detectable.

### Run the tests

From the Basement evidence directory:

```powershell
python -m pytest . -v
```

## 9. Repository Structure

```text
basement/
│
├── README.md
├── conftest.py
├── generate_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
│
├── default-unchecked/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── finished/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── unfinished/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── finished-and-unfinished/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 10. Published Evidence Verification

The published repository contains:

- `README.md`
- `conftest.py`
- `generate_expected_outputs.py`
- `generate_outputs.py`
- `test_fixture.py`
- Four scenario directories.
- Four captured source URLs.
- Four expected output files.
- Four actual output files.

The published `conftest.py` excludes `.pytest_cache` and `__pycache__` from scenario directory discovery.

All four published expected output files were compared with their corresponding actual output files. Their Git blob SHA values match exactly, confirming byte-for-byte equality.

| Scenario | Expected and actual |
|---|---|
| `default-unchecked` | Exact match |
| `finished` | Exact match |
| `unfinished` | Exact match |
| `finished-and-unfinished` | Exact match |

## 11. Scope and Limitations

This evidence establishes the observed URL-state behavior for the four captured scenarios.

It does not establish:

- A separate parent-only selection state.
- Whether Zillow applies additional server-side filtering beyond the observed URL state.
- The behavior of other Basement-related controls not represented in the captured scenarios.
- The behavior of Basement filters on Sale or Rent routes.

The shared `built` filter and geographic URL state are intentionally excluded from the Basement output.

## 12. Acceptance Criteria

The evidence is considered validated because:

- [x] The HTML source identifies the relevant controls.
- [x] The default unchecked state is documented.
- [x] Finished selection is documented.
- [x] Unfinished selection is documented.
- [x] Simultaneous Finished and Unfinished selection is documented.
- [x] The URL keys are identified.
- [x] The expected outputs are independently defined.
- [x] Actual outputs are extracted from captured URLs.
- [x] Expected and actual outputs match for all four scenarios.
- [x] The test suite passes all 57 tests.
- [x] Published scenario files have been verified.

## 13. Final Status

**Evidence ID:** `G9-SOLD-MORE-FILTERS-BASEMENT-1.0`

**Category:** Sold  
**Filter group:** More Filters  
**Filter:** Basement  
**Scenarios:** 4  
**Latest validation:** 57 passed in 0.95s  
**Expected/actual comparison:** 4 of 4 exact matches  
**Publication status:** Published and audited  
**Evidence status:** VALIDATED

This evidence is ready to serve as the reference for implementing and testing the Sold Basement filter.
