# F03 — Rent Bathrooms

## Purpose

Verify the Zillow Rent search URL-state behavior for the Bathrooms filter.

The filter is represented by:

```json
{
  "filterState": {
    "baths": {
      "min": 1
    }
  }
}
```

The `baths` object contains the selected minimum bathroom count.

## Scenario coverage

| Scenario | Expected state |
|---|---|
| any | `baths` key absent |
| 1-plus | `baths.min = 1` |
| 1.5-plus | `baths.min = 1.5` |
| 2-plus | `baths.min = 2` |
| 3-plus | `baths.min = 3` |
| 4-plus | `baths.min = 4` |

## URL-state rules

1. The Zillow route must be `/homes/for_rent/`.
2. The relevant state is `searchQueryState.filterState.baths`.
3. The `any` scenario must have no `baths` key.
4. Selected minimums must be represented by `baths.min`.
5. Integer thresholds must remain integers.
6. The `1.5` threshold must remain a floating-point number.
7. No additional bathroom-specific keys are expected.

An absent `baths` key is not equivalent to an empty `baths` object.

## Evidence structure

Each scenario directory contains:

- `input.json` — scenario definition and expected filter state.
- `expected_output.json` — expected extracted URL-state output.
- `source_url.txt` — saved Zillow source URL.

The test suite creates:

- `fixture/actual_output.json` — actual result from offline URL parsing.

## Test execution

Run from the repository root:

```powershell
python -m pytest -q docs/rent/evidence/F03-bathrooms/test_fixture.py
```

For detailed output:

```powershell
python -m pytest -v docs/rent/evidence/F03-bathrooms/test_fixture.py
```

## Verification boundary

These tests verify saved Zillow URL-state data using the shared URL-state adapter.

They do not verify:

- Live Zillow browser behavior.
- Whether the Bathrooms controls render correctly.
- Whether selecting a control in the UI generates the expected URL.
- Whether Zillow's backend applies the filter to search results.

Those require separate live UI evidence.

## Status

- [x] Scenario definitions established.
- [x] Expected URL-state mapping established.
- [ ] Offline fixture tests executed.
- [ ] Test results reviewed.
- [ ] Live UI behavior independently verified.
