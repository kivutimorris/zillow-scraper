# Number of Stories — Rent Filter Evidence

**Evidence ID:** `G9-RENT-NUMBER-OF-STORIES-1.0`  
**Category:** Rent  
**Filter:** Number of Stories  
**URL-state key:** `sto`  
**Status:** VALIDATED  
**Validation date:** 2026-12-26

---

## 1. Purpose

This directory documents the observed Zillow URL-state behavior for the Rent **Number of Stories** filter.

The evidence establishes how the `sto` filter is represented when Single Story Only is selected and when it is unchecked.

The implementation is based on captured Zillow URLs, not assumptions derived from interface labels or HTML identifiers.

## 2. Confirmed URL-state behavior

| Scenario | URL-state representation | Route |
|---|---|---|
| Single story only checked | `sto: {"value": true}` | `/homes/for_rent/` |
| Single story only unchecked | `sto` omitted | `/homes/for_rent/` |

### Important observation

The unchecked scenario does not contain:

```json
{
  "sto": {
    "value": false
  }
}
```

Instead, the `sto` property is absent from `filterState`.

The evidence generator and expected outputs preserve this distinction.

## 3. Directory structure

```text
number-of-stories/
├── single-story-only/
│   ├── fixture/
│   │   └── actual_output.json
│   ├── expected_output.json
│   └── source_url.txt
│
├── single-story-unchecked/
│   ├── fixture/
│   │   └── actual_output.json
│   ├── expected_output.json
│   └── source_url.txt
│
├── conftest.py
├── generate_outputs.py
├── README.md
└── test_fixture.py
```

## 4. URL-state key

| Key | Meaning | Observed representation |
|---|---|---|
| `sto` | Single Story Only | `{"value": true}` when selected |

Only the `sto` key is included in the scoped evidence output.

Shared Zillow search-state properties and unrelated filters are intentionally excluded.

## 5. Expected output examples

### Single story only selected

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "sto": {
      "value": true
    }
  }
}
```

### Single story only unchecked

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {}
}
```

## 6. Evidence generation

`generate_outputs.py` uses the shared URL-state adapter:

```python
from filter.functions.url_state_adapter import extract_search_query_state
```

The generator:

1. Discovers scenario directories.
2. Reads each captured `source_url.txt`.
3. Validates HTTPS, Zillow hostname, and the Rent route.
4. Extracts the decoded Zillow `searchQueryState`.
5. Scopes the extracted state to the `sto` key.
6. Preserves omission when `sto` is absent.
7. Compares extracted state against `expected_output.json`.
8. Creates `fixture/actual_output.json` atomically.
9. Skips existing actual outputs rather than overwriting them.

Run from this directory:

```powershell
python .\generate_outputs.py
```

Expected initial generation result:

```text
Number of Stories scenarios found: 2
CREATED: single-story-only
CREATED: single-story-unchecked

Created: 2
Skipped: 0
Failed:  0
```

## 7. Validation

Run:

```powershell
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
python -m pytest . -v
```

### Validation result

| Metric | Result |
|---|---:|
| Scenarios | 2 |
| Source URLs | 2 |
| Expected outputs | 2 |
| Actual outputs | 2 |
| Tests collected | 18 |
| Tests passed | 18 |
| Tests failed | 0 |
| Python compilation | Passed |

**Final result: VALIDATED**

The tests verify:

- Required scenario files exist.
- Source URLs use the Rent route.
- Extracted URL-state matches expected output.
- Actual output matches expected output.
- Only the recognized `sto` filter is included.
- Selected state is represented as boolean `true`.
- Unchecked state preserves omission of `sto`.

## 8. Evidence limitations

The following behaviors have not been established by the current captures:

- Combinations of Number of Stories with other Rent filters.
- Interactions between `sto` and other property features.
- Behavior when other story-related options are selected, if available.
- Default behavior from a separately captured baseline URL.
- Whether Zillow changes the route under other Number of Stories configurations.
- Explicit `sto: {"value": false}` behavior.

An omitted key must not be interpreted as proof of every possible unchecked or default-state behavior.

Additional captures are required before documenting these cases.

## 9. Implementation boundary

This evidence validates the captured URL-state behavior only.

It does not independently authorize changes to:

- The shared URL-state adapter.
- The Rent application filter implementation.
- Shared Sale or Sold filter logic.
- Search URL construction.
- Other filter categories.

Any application integration should use the confirmed `sto` representation and preserve the distinction between an omitted key and an explicit value.

---

**Evidence ID:** `G9-RENT-NUMBER-OF-STORIES-1.0`  
**Status:** `VALIDATED`  
**Test result:** `18 passed, 0 failed`