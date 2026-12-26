# Pricing — Rent Filter URL-State Evidence

**Evidence ID:** G9-RENT-PRICING-1.0  
**Status:** VALIDATED  
**Date:** 2026-12-26  
**Category:** Rent  
**Filter group:** More Filters → Pricing

## 1. Purpose

This evidence documents the Zillow URL-state representation of two Rent filters:

- Deals & special offers
- Short-term lease available

It captures checked, unchecked, and combined states using observed Zillow URLs. The evidence is scoped to the filter keys confirmed by those captures.

## 2. Confirmed URL-State Keys

| Filter | URL-state key | Checked representation |
|---|---|---|
| Deals & special offers | `promo` | `{"value": true}` |
| Short-term lease available | `stl` | `{"value": true}` |

Both filters use boolean `true` when checked.

In the captured unchecked scenarios, the corresponding key is omitted from `filterState`. Omission is preserved; it is not represented as `false`, `null`, or an empty object.

## 3. Captured Scenarios

All six source URLs use the route:

`/homes/for_rent/`

| Scenario | `promo` | `stl` |
|---|---|---|
| `deals-special-offers-checked` | `{"value": true}` | Omitted |
| `deals-special-offers-unchecked` | Omitted | Omitted |
| `short-term-lease-checked` | Omitted | `{"value": true}` |
| `short-term-lease-unchecked` | Omitted | Omitted |
| `both-checked` | `{"value": true}` | `{"value": true}` |
| `both-unchecked` | Omitted | Omitted |

The combined captures confirm that both keys can appear together when both filters are checked, and both are omitted in the captured unchecked state.

## 4. Evidence Directory Structure

Each scenario contains three files:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — expected normalized, scoped URL-state output.
- `fixture/actual_output.json` — generated actual output.

The directory also contains:

- `generate_outputs.py` — extracts and generates scoped URL-state outputs.
- `conftest.py` — configures the project import path for tests.
- `test_fixture.py` — validates source URLs, expected states, and generated outputs.
- `README.md` — this documentation.

## 5. Output Schema and Scope

Generated outputs use this structure:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "promo": {
      "value": true
    }
  }
}
```

The example illustrates the Deals & special offers checked state.

Only the confirmed Pricing keys (`promo` and `stl`) are retained in the scoped output. Shared Zillow URL-state fields and unrelated filters are excluded.

The generator uses the shared URL-state adapter:

`filter.functions.url_state_adapter.extract_search_query_state`

It validates the source URL, expected Zillow host and route, extracts the URL state, scopes the confirmed keys, and writes outputs atomically.

Existing actual outputs are not overwritten.

## 6. Validation

The test suite checks:

- Required scenario files exist.
- Source URLs use HTTPS and an allowed Zillow hostname.
- All captured URLs use `/homes/for_rent/`.
- Source URL state matches each scenario's expected state.
- Expected output matches the scenario definition.
- Actual output matches expected output.
- Output route and filter-key scope are correct.
- Checked values are boolean `true`.
- Unchecked keys are omitted rather than represented as false.
- Combined checked and unchecked captures retain their exact observed states.

### Test result

```text
42 passed in 0.52s
```

Python syntax compilation also completed successfully for:

- `generate_outputs.py`
- `conftest.py`
- `test_fixture.py`

## 7. Evidence Limitations

This evidence establishes only the URL states represented by the six captured scenarios.

It does not establish:

- A general no-filter baseline.
- Every possible combination with other Rent filters.
- Dependencies or incompatibilities with unrelated filters.
- Any route transition outside the captured `/homes/for_rent/` route.
- Behavior for values or states not present in the source captures.

No additional behavior should be inferred from the UI labels alone.

## 8. Implementation Boundary

This evidence validates observed URL-state behavior only.

It does not authorize changes to the application, shared URL-state adapter, filter architecture, or other protected project components. Any application integration should be handled as a separately scoped and approved task.

## 9. Final Status

**G9-RENT-PRICING-1.0 — VALIDATED**

- 6 captured scenarios.
- 2 confirmed URL-state keys.
- 6 expected outputs.
- 6 actual outputs.
- 42 passing tests.
- Python syntax compilation successful.