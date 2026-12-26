# G9-SOLD-PRICE-1.0 — Sold Price Filter Evidence

**Status:** VALIDATED  
**Date:** 2026-12-26  
**Category:** Sold  
**Filter:** Price range

## 1. Purpose

This evidence documents the observed Zillow URL-state behavior for the Price filter on the Recently Sold search page.

It covers maximum-only, minimum-only, and combined minimum-and-maximum price selections.

## 2. Confirmed URL behavior

All three captured source URLs use:

`https://www.zillow.com/homes/recently_sold/`

The confirmed URL-state key is:

`filterState.price`

| Scenario | Observed price state |
|---|---|
| `max-only` | `{"max": 10000}` |
| `min-only` | `{"min": 10000}` |
| `min-max` | `{"min": 20000, "max": 30000}` |

### Observations

- Price bounds are represented as numeric integers.
- A maximum-only selection contains `max` and omits `min`.
- A minimum-only selection contains `min` and omits `max`.
- A combined selection contains both `min` and `max`.
- An omitted bound is not represented as `null` or zero.
- The scoped evidence output includes only the `price` filter and excludes unrelated shared search flags.

## 3. Evidence scenarios

Each scenario directory contains:

- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — manually defined expected scoped state.
- `fixture/actual_output.json` — state extracted from the captured URL using the shared URL-state adapter.

Scenarios:

1. `max-only`
2. `min-only`
3. `min-max`

## 4. Output schema

Each actual output uses this structure:

```json
{
    "route": "/homes/recently_sold/",
    "filter_state": {
        "price": {
            "max": 10000
        }
    }
}
```

This illustrates the maximum-only scenario. The other scenarios preserve their respective captured bounds and values.

## 5. Generator

Run from this directory:

```powershell
python .\generate_outputs.py
```

The generator:

- Validates HTTPS and the Zillow hostname.
- Requires the `/homes/recently_sold/` route.
- Extracts URL state through `filter.functions.url_state_adapter`.
- Validates the captured price state against the scenario expectation.
- Checks that captured bounds are positive integers.
- Writes output atomically.
- Preserves existing populated actual-output files.

## 6. Tests

Run:

```powershell
python -m pytest . -v
```

Latest recorded result:

**27 passed in 0.20s**

The tests validate the evidence fixtures, expected route, and scoped price state.

## 7. Evidence limitations

This evidence establishes only the three captured scenarios.

The following behaviors have not been established:

- Default or no-selection behavior.
- Zero, negative, decimal, or non-numeric price bounds.
- Equal or inverted minimum and maximum values.
- Combinations with other Sold filters.
- Behavior outside the captured Recently Sold route.

No conclusions about these untested cases should be inferred from this evidence.

## 8. Implementation boundary

This is URL-state evidence only. It does not authorize changes to the shared URL-state adapter, application filters, or other protected project files.