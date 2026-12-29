# Sale Bedrooms Filter Evidence

**Evidence ID:** `G6-SALE-BEDROOMS-1.0`  
**Version:** 1.0  
**Category:** Sale  
**Filter:** Bedrooms  
**Route:** `/homes/for_sale/`  
**Status:** Verified

## 1. Purpose

This evidence documents how Zillow represents the Bedrooms filter in the Sale search URL.

It records the observed URL state for each supported scenario and verifies that the shared URL-state adapter extracts the expected filter state.

## 2. Observed Filter Mapping

The Bedrooms filter uses the `beds` key inside `filterState`.

| Scenario | `filterState.beds` |
|---|---|
| Any | Absent |
| 1+ | `{"min": 1}` |
| 2+ | `{"min": 2}` |
| 3+ | `{"min": 3}` |
| 4+ | `{"min": 4}` |
| 5+ | `{"min": 5}` |

### No selection

When Bedrooms is set to Any, Zillow omits the `beds` key entirely.

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {}
}
```

### Selected minimum bedrooms

When a minimum bedroom count is selected, Zillow represents it using the `min` property.

Example: 3+ bedrooms.

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "beds": {
      "min": 3
    }
  }
}
```

## 3. Evidence Scenarios

Six scenarios were captured:

- `any`
- `1-plus`
- `2-plus`
- `3-plus`
- `4-plus`
- `5-plus`

Each scenario contains:

- `source_url.txt` — captured Zillow search URL.
- `expected_output.json` — independently defined expected output.
- `fixture/actual_output.json` — output extracted using the shared URL-state adapter.

## 4. Extraction Scope

The extraction focuses exclusively on the Bedrooms filter.

Unrelated URL state, including sorting preferences, is excluded from the expected and actual outputs.

The shared adapter is:

`filter/functions/url_state_adapter.py`

The extraction function is:

`extract_search_query_state`

## 5. Scripts

| File | Responsibility |
|---|---|
| `create_expected_outputs.py` | Creates independently defined expected outputs and validates captured URL state. |
| `generate_outputs.py` | Extracts actual Bedrooms state using the shared adapter. |
| `test_fixture.py` | Verifies source URLs, expected outputs, actual outputs, and equality. |

Existing populated outputs are protected against accidental overwriting unless the scripts are explicitly run with the overwrite option.

## 6. Test Coverage

The test suite covers:

1. Source URL existence.
2. Sale route validation.
3. Captured Bedrooms filter state.
4. Expected output existence.
5. Expected output structure and scope.
6. Actual output existence.
7. Actual versus expected equality.
8. Actual output structure and scope.

**Test result:** `48 passed in 0.47s`

All six scenarios passed.

## 7. Reproduction

Run from the project root:

```powershell
python -m pytest .\docs\sale\evidence\bedrooms\test_fixture.py -v
```

To regenerate actual outputs:

```powershell
python .\docs\sale\evidence\bedrooms\generate_outputs.py
```

To regenerate expected outputs:

```powershell
python .\docs\sale\evidence\bedrooms\create_expected_outputs.py
```

## 8. Scope Limitations

This evidence documents only the observed Sale Bedrooms URL behavior for the six scenarios listed above.

It does not establish behavior for:
- Exact bedroom counts.
- Bedroom ranges.
- Other property categories.
- Rent or Sold searches.
- Interactions with other filters.

Those behaviors require separate evidence.

## 9. Conclusion

The six captured Sale Bedrooms scenarios are verified.

The observed mapping is consistent:

- Any selection: `beds` absent.
- Minimum bedroom selection: `beds.min` contains the selected minimum.

The expected and actual outputs match across all six scenarios, and the fixture test suite passes all 48 tests.