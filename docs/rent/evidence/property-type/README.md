
# Rent Property Type Evidence

## 1. Purpose

This directory contains evidence and automated tests for Rent Property Type filter combinations.

The scenarios cover single and multiple home-type selections combined with rental-space selections.

The evidence is organized into:

- `single-home-type/`
- `multiple-home-types/`

Each scenario contains:

- `source_url.txt` — original Zillow URL used as the source.
- `input.json` — scenario input description.
- `expected_output.json` — expected route and Property Type filter state.
- `fixture/actual_output.json` — actual route and filter state extracted from the source URL.

## 2. Scenario Coverage

The current evidence suite contains 21 scenarios.

| Scenario group | Scenarios |
|---|---:|
| Single home type | 12 |
| Multiple home types | 9 |
| **Total** | **21** |

### Single home types

The following home-type selections are covered:

- Any
- Houses
- Apartments and Condos
- Townhomes

Each is tested with:

- Any
- Entire Place
- Room for Rent

### Multiple home types

The following combinations are covered:

- Houses and Apartments/Condos
- Houses and Townhomes
- Apartments/Condos and Townhomes

Each combination is tested with:

- Any
- Entire Place
- Room for Rent

## 3. Actual Output Generation

The script:

`generate_actual_outputs.py`

generates actual output fixtures from the original `source_url.txt` files.

It uses the shared URL-state adapter:

`filter/functions/url_state_adapter.py`

The extractor:

1. Reads each scenario's original Zillow URL.
2. Extracts the URL route.
3. Parses the `searchQueryState`.
4. Selects the relevant Rent Property Type filter keys.
5. Preserves explicitly supplied Boolean values, including `false`.
6. Writes the result to `fixture/actual_output.json`.

The extractor does not infer missing filter values as `false`.

### Generate outputs

From the repository root:

```powershell
python .\docs\rent\evidence\property-type\generate_actual_outputs.py
```

By default, existing actual-output fixtures are preserved.

To explicitly regenerate existing outputs:

```powershell
python .\docs\rent\evidence\property-type\generate_actual_outputs.py --overwrite
```

Use the overwrite option only when regeneration is intended.

## 4. Actual Output Schema

Each actual output uses the following structure:

```json
{
  "route": "/rooms-for-rent/",
  "filter_state": {
    "fr": {
      "value": true
    },
    "apco": {
      "value": false
    }
  }
}
```

The example illustrates the structure only. Each scenario's actual values are independently extracted from its own source URL.

Only relevant Property Type filter keys present in the source URL are included.

## 5. Automated Verification

The pytest harness consists of:

- `conftest.py`
- `test_fixture.py`

The harness discovers scenarios from their `expected_output.json` files and loads actual outputs from:

`fixture/actual_output.json`

Four checks are performed for every scenario:

1. Actual output exists.
2. Expected and actual outputs have the required structure.
3. Actual route matches the expected route.
4. Actual filter state matches the expected filter state.

The comparison checks exact JSON value types. In particular, Boolean values are compared strictly, so `true` and `1` are not treated as equivalent.

## 6. Verification Record

### Verification date: 2026-12-25

**Test command:**

```powershell
python -m pytest .\docs\rent\evidence\property-type -v
```

**Result:**

| Metric | Result |
|---|---:|
| Scenarios discovered | 21 |
| Tests collected | 84 |
| Passed | 84 |
| Failed | 0 |
| Skipped | 0 |

**Pytest summary:**

```text
collected 84 items

84 passed in 2.55s
```

<badge color="success">84 / 84 tests passed</badge>

The verification confirms that all 21 actual-output fixtures match their corresponding expected route and filter state.

## 7. Verification Scope and Limitations

This evidence suite performs offline URL-state parsing and fixture comparison.

It verifies:

- URL route extraction.
- `searchQueryState` parsing through the shared adapter.
- Extraction of relevant Rent Property Type filter values.
- Preservation of explicit Boolean values.
- Equality between actual and expected fixture data.

It does **not** independently verify:

- Live Zillow website behavior.
- Whether Zillow currently accepts every tested filter combination.
- Browser interaction or filter selection in the running application.
- Application-level integration or end-to-end scraping.
- Whether Zillow's URL behavior will remain unchanged.

Passing these tests establishes offline parser and fixture consistency, not live application correctness.

## 8. Maintenance Rules

When adding a new scenario:

1. Create its scenario directory under the appropriate category.
2. Add the original `source_url.txt`.
3. Add `input.json`.
4. Add an independently derived `expected_output.json`.
5. Generate `fixture/actual_output.json` using the extraction script.
6. Run the complete pytest suite.

Do not derive expected output by copying actual output. Expected values must be independently established from the scenario's intended behavior and source evidence.

Preserve original source URLs and existing evidence when updating scenarios.

## 9. Current Status

The Rent Property Type offline combination evidence suite has completed its verification run.

- 21 scenarios documented.
- 21 actual-output fixtures present.
- 84 automated checks passed.
- No test failures or skips.

Further browser-level and application-integration verification remains a separate task.
