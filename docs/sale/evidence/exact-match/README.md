# Sale Exact Match Filter Evidence

**Evidence ID:** `G6-SALE-EXACT-MATCH-1.0`  
**Version:** 1.0  
**Category:** Sale  
**Filter:** Exact Bedrooms Match  
**Route:** `/homes/for_sale/`  
**Status:** Verified

## 1. Purpose

This evidence documents how Zillow represents exact bedroom-count selections in the Sale search URL state.

It verifies that selecting an exact bedroom count produces both a `min` and `max` value under `filterState.beds`.

## 2. Scenarios

| Scenario | Expected `beds.min` | Expected `beds.max` |
|---|---:|---:|
| Studio | 0 | 0 |
| 1 bedroom | 1 | 1 |
| 2 bedrooms | 2 | 2 |
| 3 bedrooms | 3 | 3 |
| 4 bedrooms | 4 | 4 |
| 5 bedrooms | 5 | 5 |

## 3. Observed URL-State Structure

The relevant state for each scenario follows this structure:

```json
{
  "route": "/homes/for_sale/",
  "filterState": {
    "beds": {
      "min": 2,
      "max": 2
    }
  }
}
```

The example represents the 2-bedroom exact-match scenario.

Studio is represented by integer values `0` and `0`, not by an omitted `beds` key.

## 4. Interpretation

Exact bedroom matching is represented by an inclusive range whose minimum and maximum are equal.

This is distinct from minimum-bedroom filtering, where only the `min` value is present.

The evidence therefore establishes:

- Studio: `min=0`, `max=0`
- Exact N bedrooms: `min=N`, `max=N`
- Both values are JSON integers.
- The route remains `/homes/for_sale/` across all six scenarios.

## 5. Evidence Files

Each scenario directory contains:

- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — independently authored expected state.
- `fixture/actual_output.json` — output extracted using the shared URL-state adapter.

Root-level scripts:

- `create_expected_outputs.py`
- `generate_outputs.py`
- `test_fixture.py`

## 6. Extraction and Validation

Actual outputs are generated using:

`filter/functions/url_state_adapter.py`

The extractor reads the captured source URL and extracts its `searchQueryState`. The evidence output isolates the route and `filterState.beds`.

Existing populated actual-output files are protected from accidental overwriting.

## 7. Test Results

Command:

```powershell
python -m pytest .\test_fixture.py -v
```

Result:

**18 passed in 0.43s**

Test coverage:

| Test group | Tests |
|---|---:|
| Expected output validation | 6 |
| Source URL and adapter validation | 6 |
| Actual vs expected comparison | 6 |
| **Total** | **18** |

All six scenarios passed.

## 8. Scope and Limitations

This evidence covers only the Sale exact-bedroom-match URL state.

It does not establish behavior for:

- Minimum-bedroom selections.
- Bedroom and bathroom combinations.
- Property-type interactions.
- Rent or Sold search categories.
- Zillow result counts or listing availability.

Unrelated URL-state fields are intentionally excluded from the normalized evidence outputs.

## 9. Conclusion

The six captured scenarios consistently demonstrate that Zillow represents exact bedroom selections using equal `min` and `max` values in `filterState.beds`.

The evidence is verified by source URL extraction and fixture comparison, with all 18 tests passing.