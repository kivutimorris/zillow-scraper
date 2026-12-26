# G9-SOLD-BATHROOMS-1.0

## Evidence Status: VALIDATED

**Category:** Sold  
**Filter:** Bathrooms  
**Route:** `/homes/recently_sold/`  
**Scenarios:** 6  
**Validation:** 30 tests passed  
**Date:** 2026-12-26

## 1. Objective

Document how Zillow represents the Sold Bathrooms filter in the URL's `searchQueryState`.

This evidence establishes the observed URL-state behavior for the available bathroom minimum thresholds and the unfiltered state.

## 2. Scenario inventory

| Scenario | URL-state representation |
|---|---|
| Any | `baths` omitted |
| 1+ | `baths: {"min": 1}` |
| 1.5+ | `baths: {"min": 1.5}` |
| 2+ | `baths: {"min": 2}` |
| 3+ | `baths: {"min": 3}` |
| 4+ | `baths: {"min": 4}` |

All six captured URLs use:

`/homes/recently_sold/`

## 3. Important observations

- The filter key is `baths`.
- Minimum thresholds are stored under `baths.min`.
- Integer thresholds are JSON numbers, not strings.
- The 1.5 threshold is preserved as a decimal JSON number.
- Selecting Any removes the `baths` key rather than assigning `null`, an empty object, or a default value.
- The captured URLs also contain unrelated filter-state entries. These are excluded from the scoped bathroom output.

## 4. Evidence structure

Each scenario contains:

- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — independently defined expected route and scoped filter state.
- `fixture/actual_output.json` — output extracted through the shared URL-state adapter.

Scenario directories:

```text
any/
1-plus/
1.5-plus/
2-plus/
3-plus/
4-plus/
```

## 5. Extraction implementation

The generator is:

`generate_outputs.py`

It uses:

`filter.functions.url_state_adapter.extract_search_query_state`

The generator:

1. Validates HTTPS and the Zillow hostname.
2. Validates the Sold route.
3. Requires exactly one `searchQueryState` parameter.
4. Extracts the decoded state through the shared adapter.
5. Validates the observed bathroom threshold.
6. Preserves numeric types.
7. Retains only the `baths` filter in the scoped output.
8. Writes outputs without overwriting existing populated fixtures.

The expected-output manifest is maintained separately in:

`create_expected_outputs.py`

## 6. Automated validation

Test files:

- `conftest.py`
- `test_fixture.py`

Run from this directory:

```powershell
python -m pytest . -v
```

**Recorded result:**

```text
collected 30 items
30 passed in 0.30s
```

The tests cover file existence, Sold route validation, expected-output integrity, exact expected-versus-actual comparison, filter isolation, omission behavior, and numeric types.

## 7. Scope limitations

This evidence establishes only the six captured states.

It does not establish:

- Maximum bathroom thresholds.
- Exact-match bathroom selection.
- Combined bathroom and other-filter behavior.
- Zero, negative, or invalid bathroom values.
- Every possible Zillow UI state or future URL behavior.

These cases require separate evidence before implementation assumptions are made.

## 8. Implementation boundary

This document records observed behavior. It does not authorize changes to the shared URL-state adapter, search-profile manager, URL builder, or application UI.

Any future implementation should use this evidence as its reference and retain the distinction between an omitted `baths` key and an explicitly populated value.