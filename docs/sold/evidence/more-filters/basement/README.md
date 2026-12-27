# G9 Sold More Filters — Basement

**Evidence ID:** `G9-SOLD-MORE-FILTERS-BASEMENT-1.0`  
**Category:** Sold  
**Filter group:** More Filters  
**Filter:** Basement  
**Route:** `/homes/recently_sold/`  
**Status:** VALIDATED  
**Test result:** 29 passed in 0.67s

---

## 1. Purpose

This evidence project documents how Zillow represents the Basement filter in the URL state for Sold property searches.

It verifies the relationship between the parent **Has basement** checkbox and its two child options:

- Finished
- Unfinished

The evidence records four distinct UI states, their corresponding URL parameters, and the extracted basement-specific state.

The objective is to establish a reproducible reference for future implementation of the Sold search filters.

## 2. Source evidence

The source HTML reference is:

```text
docs/sold/html_snippets/basement.html
```

The observed controls are:

| UI control | HTML checkbox ID | URL key |
|---|---|---|
| Has basement | `basementFilters` | `hbas` |
| Finished | `basementFilters-subcategory_isBasementFinished` | `basf` |
| Unfinished | `basementFilters-subcategory_isBasementUnfinished` | `basu` |

The parent checkbox is unchecked by default.

Checking **Has basement** reveals the Finished and Unfinished child options.

The HTML establishes the control labels and checkbox identifiers. The captured Zillow URLs establish the observed URL-state behavior.

## 3. Scenario inventory

Four scenarios are included.

| Scenario | UI state | `hbas` | `basf` | `basu` |
|---|---|---|---|---|
| `default-unchecked` | Has basement unchecked | Omitted | Omitted | Omitted |
| `finished` | Has basement + Finished | `true` | `true` | Omitted |
| `unfinished` | Has basement + Unfinished | `true` | Omitted | `true` |
| `finished-and-unfinished` | Has basement + both options | `true` | `true` | `true` |

### 3.1 Default unchecked

Scenario:

```text
default-unchecked
```

Observed state:

```json
{}
```

None of the three basement-related keys is present in the URL's `filterState`.

This scenario represents the default unchecked state. It is not a selected parent-only state.

### 3.2 Finished

Scenario:

```text
finished
```

Observed state:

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

The parent Has basement key and Finished key are present.

The Unfinished key is omitted.

### 3.3 Unfinished

Scenario:

```text
unfinished
```

Observed state:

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

The parent Has basement key and Unfinished key are present.

The Finished key is omitted.

### 3.4 Finished and Unfinished

Scenario:

```text
finished-and-unfinished
```

Observed state:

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

All three keys are present with boolean `true` values.

This confirms the captured state where both child options are selected.

## 4. URL-state observations

### 4.1 Route

All four source URLs use:

```text
/homes/recently_sold/
```

### 4.2 URL keys

| Key | Observed association | Value |
|---|---|---|
| `hbas` | Has basement | `{"value": true}` |
| `basf` | Finished | `{"value": true}` |
| `basu` | Unfinished | `{"value": true}` |

### 4.3 Omitted keys

Unselected basement options are represented by omitted keys in the captured URLs.

The observed behavior is:

- Default unchecked: all three keys omitted.
- Finished: `basu` omitted.
- Unfinished: `basf` omitted.
- Both selected: no basement keys omitted.

The evidence does not replace omitted keys with explicit `false`, `null`, or empty objects.

### 4.4 Parent-only state

No separate parent-only URL state is included.

The captured evidence establishes the default unchecked state and the three selected child-option combinations. It does not establish a distinct URL representation for Has basement selected while both child options remain unchecked.

No additional behavior is inferred beyond the captured URLs.

### 4.5 Shared filter state

All four supplied source URLs also contain the Year Built filter:

```json
{
    "built": {
        "max": 2025,
        "min": 2020
    }
}
```

This filter is retained in the original source URLs but excluded from the basement-specific actual outputs.

The source URLs also contain geographic and map-state information. Those unrelated values are not part of the basement comparison.

## 5. Directory structure

```text
basement/
│
├── README.md
├── conftest.py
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

Each scenario contains:

| File | Purpose |
|---|---|
| `source_url.txt` | Captured Zillow URL for the scenario |
| `expected_output.json` | Independently defined expected basement state |
| `fixture/actual_output.json` | Basement state extracted from the source URL |

## 6. Expected and actual output format

The output structure is:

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

For the default unchecked scenario:

```json
{
    "route": "/homes/recently_sold/",
    "basement": {}
}
```

The `basement` object contains only the keys relevant to this evidence project.

The `route` field records the extracted search route.

The original source URLs remain the source evidence.

## 7. Generator

File:

```text
generate_outputs.py
```

The generator uses the shared URL-state adapter:

```python
from filter.functions.url_state_adapter import (
    extract_search_query_state,
)
```

It processes the four registered scenarios and performs the following operations:

1. Reads each scenario's `source_url.txt`.
2. Validates HTTPS.
3. Validates the Zillow hostname.
4. Validates the expected Sold route.
5. Checks that exactly one `searchQueryState` parameter exists.
6. Extracts the search state using the shared adapter.
7. Extracts only the `hbas`, `basf`, and `basu` keys.
8. Compares the extracted state against the independent scenario manifest.
9. Writes the result to `fixture/actual_output.json`.

### 7.1 Output preservation

Existing populated actual-output files are preserved by default.

Run:

```powershell
python .\generate_outputs.py
```

To intentionally replace existing actual outputs:

```powershell
python .\generate_outputs.py --overwrite
```

The generator does not create or overwrite `expected_output.json`.

## 8. Test configuration

File:

```text
conftest.py
```

The independent scenario manifest is:

```python
SCENARIOS = {
    "default-unchecked": {},

    "finished": {
        "hbas": {"value": True},
        "basf": {"value": True},
    },

    "unfinished": {
        "hbas": {"value": True},
        "basu": {"value": True},
    },

    "finished-and-unfinished": {
        "hbas": {"value": True},
        "basf": {"value": True},
        "basu": {"value": True},
    },
}
```

The configuration provides:

- Evidence root and project root paths.
- Expected route.
- Scenario names and directories.
- Source URL loading.
- URL-state extraction.
- Basement-specific state extraction.
- Independent expected-state definitions.

Only basement-specific keys are compared. The shared Year Built filter and unrelated geographic state are excluded from that comparison.

## 9. Test suite

File:

```text
test_fixture.py
```

The suite validates the following:

| Test | Validation |
|---|---|
| `test_exactly_four_scenario_directories` | Only the four registered scenario directories exist |
| `test_source_url_exists` | Every scenario has a non-empty source URL |
| `test_actual_output_exists` | Every scenario has an actual output file |
| `test_actual_output_is_valid_json` | Actual outputs contain valid JSON |
| `test_actual_output_route` | Every output uses the expected Sold route |
| `test_actual_output_has_only_basement_keys` | Outputs contain no unrelated basement keys |
| `test_actual_output_matches_manifest` | Extracted states match the independent manifest |
| `test_basement_values_are_boolean_true` | Selected filter values retain boolean `true` types |

The parameterized tests execute against all four scenarios.

## 10. Validation result

Test command:

```powershell
python -m pytest . -v
```

<pre>
29 passed in 0.67s
</pre>

**Validation outcome: PASS**

The local test run confirms:

- All four scenarios are registered.
- All four source URLs are present.
- All four actual output files are present.
- JSON outputs are valid.
- All outputs use `/homes/recently_sold/`.
- Basement-specific keys match the independent manifest.
- Selected values retain boolean types.
- Omitted keys remain omitted.

## 11. Scope and limitations

This evidence project documents only the Basement filter for Sold searches.

It does not implement the production filter behavior.

It does not establish:

- A distinct parent-only selected URL state.
- Behavior for other property-search categories.
- Whether Zillow will retain these URL keys unchanged in future releases.
- The meaning of unrelated filter keys.

The captured source URLs include other active search conditions, including Year Built. These conditions are intentionally excluded from basement-specific output comparisons.

## 12. Final status

**Evidence ID:** `G9-SOLD-MORE-FILTERS-BASEMENT-1.0`

**Category:** Sold → More Filters → Basement

**Scenarios:** 4

**Expected route:** `/homes/recently_sold/`

**Test result:** 29 passed in 0.67s

**Status:** VALIDATED

The four captured scenarios establish the observed URL-state representation for the default unchecked state, Finished, Unfinished, and both child options selected.

This evidence is ready to serve as a reference for future implementation and regression testing of the Sold Basement filter.