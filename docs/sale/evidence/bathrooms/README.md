

# Sale Bathrooms Filter Evidence

**Evidence ID:** `G6-SALE-BATHROOMS-1.0`  
**Version:** 1.0  
**Status:** Verified  
**Category:** Sale  
**Filter:** Bathrooms (`baths`)

## 1. Purpose

Document the observed Zillow Sale bathrooms filter URL state and verify that the shared URL-state adapter extracts the correct normalized output.

## 2. Scope

Canonical route:

`/homes/for_sale/`

The evidence covers six scenarios:

| Scenario | Observed `filterState.baths` |
|---|---|
| `any` | Key absent |
| `1-plus` | `{"min": 1}` |
| `1.5-plus` | `{"min": 1.5}` |
| `2-plus` | `{"min": 2}` |
| `3-plus` | `{"min": 3}` |
| `4-plus` | `{"min": 4}` |

## 3. Key observations

- The `any` scenario has no `baths` key in `filterState`.
- Selected bathroom thresholds are represented by the `min` property.
- The `1.5-plus` threshold is represented as a JSON number with a fractional value (`1.5`).
- The observed route remains `/homes/for_sale/` for all six scenarios.
- Unrelated URL state, including map, pagination, and sorting settings, is excluded from the normalized output.

## 4. Normalized output

The expected output contains:

- `route`
- `filter_state`

For `any`:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {}
}
```

For `1.5-plus`:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "baths": {
      "min": 1.5
    }
  }
}
```

## 5. Evidence structure

Each scenario directory contains:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — independently authored expected normalized state.
- `fixture/actual_output.json` — output generated through the shared URL-state adapter.

The root directory contains:

- `create_expected_outputs.py`
- `generate_outputs.py`
- `test_fixture.py`

Existing populated expected and actual outputs are preserved unless overwrite is explicitly requested.

## 6. Verification

Actual outputs were generated using:

`filter.functions.url_state_adapter.extract_search_query_state`

All six actual outputs matched their corresponding expected outputs.

Test command:

```powershell
python -m pytest .\test_fixture.py -v
```

Result:

**50 passed, 10 skipped in 0.35s**

The fractional-value-specific checks apply to the `1.5-plus` scenario; other scenarios are skipped by those checks.

## 7. Conclusion

The Sale bathrooms filter behavior is documented and verified for all six tested scenarios. The evidence confirms that the shared adapter preserves the fractional threshold and correctly omits the bathrooms filter when no selection is made.

