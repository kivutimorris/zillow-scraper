# G9 Sold — More Filters: Must Have Garage Evidence

**Evidence ID:** `G9-SOLD-MORE-FILTERS-GARAGE-1.0`  
**Status:** VALIDATED  
**Date:** 2026-12-27

## 1. Purpose

This evidence records how Zillow serializes the **Must have garage** checkbox in the Sold search URL.

It tests the checkbox independently across five Parking spots selections: Any, 1+, 2+, 3+, and 4+.

The evidence distinguishes the garage checkbox state from the separate Parking spots filter.

## 2. Source

- **Page:** Zillow Sold search
- **Route:** `/homes/recently_sold/`
- **HTML source:** `docs/sold/html_snippets/more_filters.html`
- **Garage control label:** Must have garage
- **Garage HTML ID:** `hasGarage`
- **Garage URL key:** `gar`
- **Parking spots URL key:** `parks`

The source HTML identifies the UI control. The captured source URLs establish the serialized URL-state behavior.

## 3. Scenario inventory

There are 10 scenarios across two checkbox states.

| Checkbox state | Parking spots scenarios |
|---|---|
| Checked | Any, 1+, 2+, 3+, 4+ |
| Unchecked | Any, 1+, 2+, 3+, 4+ |

Each scenario contains:

- `source_url.txt`
- `expected_output.json`
- `fixture/actual_output.json`

## 4. Observed URL-state behavior

### 4.1 Garage checkbox checked

The `gar` key is explicitly present:

```json
{
  "gar": {
    "value": true
  }
}
```

This representation was observed in all five checked scenarios.

### 4.2 Garage checkbox unchecked

The `gar` key is omitted entirely.

It is not serialized as `false`, `null`, or an empty object in the captured scenarios.

### 4.3 Parking spots interaction

The separate Parking spots filter remains represented by `parks`:

| Selection | Observed state |
|---|---|
| Any | `parks` omitted |
| 1+ | `parks.min = 1` |
| 2+ | `parks.min = 2` |
| 3+ | `parks.min = 3` |
| 4+ | `parks.min = 4` |

The `parks` values are integers.

Changing the garage checkbox does not change the observed `parks.min` value.

## 5. Expected state matrix

| Scenario | `gar` | `parks` |
|---|---|---|
| checked/any | `{"value": true}` | omitted |
| checked/1-plus | `{"value": true}` | `{"min": 1}` |
| checked/2-plus | `{"value": true}` | `{"min": 2}` |
| checked/3-plus | `{"value": true}` | `{"min": 3}` |
| checked/4-plus | `{"value": true}` | `{"min": 4}` |
| unchecked/any | omitted | omitted |
| unchecked/1-plus | omitted | `{"min": 1}` |
| unchecked/2-plus | omitted | `{"min": 2}` |
| unchecked/3-plus | omitted | `{"min": 3}` |
| unchecked/4-plus | omitted | `{"min": 4}` |

All scenarios retain:

```json
{
  "route": "/homes/recently_sold/"
}
```

## 6. Generator

`generate_outputs.py` uses the shared URL-state adapter:

`filter/functions/url_state_adapter.py`

The generator:

1. Reads the existing source URL for each scenario.
2. Validates HTTPS and the Zillow hostname.
3. Validates the expected Sold route.
4. Extracts the decoded `searchQueryState`.
5. Reads the nested `filterState`.
6. Projects only `gar` and `parks` into the evidence output.
7. Compares the extracted state against the independent expected manifest.
8. Writes actual outputs atomically.
9. Preserves existing populated expected and actual output files.
10. Does not modify or regenerate source URLs.

The expected manifest records the observed states independently of adapter output.

## 7. Tests

`test_fixture.py` validates:

- All 10 registered scenarios.
- Source URL existence and validity.
- Expected and actual output existence.
- Adapter extraction against the expected state.
- Exact `gar` checkbox behavior.
- Independent `parks` minimum values.
- Integer types for parking minimums.
- Omission of `gar` when unchecked.
- Omission of `parks` for Any.
- The expected Sold route.
- Exclusion of unrelated filter-state keys.

### Test result

```text
154 passed in 2.71s
```

**Result:** All 154 tests passed with no failures.

## 8. Evidence limitations

This evidence documents the observed URL serialization only.

It does not infer additional behavior from the `gar` key name, nor does it establish how Zillow internally interprets garage availability.

The tested scenarios use captured URLs with other filters present. Those unrelated filters are deliberately excluded from this evidence.

The evidence does not establish behavior for combinations with other filters beyond the Parking spots selections tested here.

## 9. Implementation boundary

The observed mapping can be used as a reference for future Sold filter implementation:

- Checked: `gar.value = true`
- Unchecked: omit `gar`
- Parking spots: independently map to `parks.min`

This evidence does not authorize changes to shared application code or protected filter modules.

## 10. Final status

**G9-SOLD-MORE-FILTERS-GARAGE-1.0 — VALIDATED**

All 10 scenarios have source URLs, expected outputs, and adapter-generated actual outputs. The local test suite reports 154 passing tests.

GitHub publication and remote file verification remain separate steps.