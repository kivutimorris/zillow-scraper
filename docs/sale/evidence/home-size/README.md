# Home Size Filter Evidence

**Evidence ID:** `G8-SALE-HOME-SIZE-1.0`  
**Category:** Sale  
**Filter:** Home Size (square footage)  
**Route:** `/homes/for_sale/`

## 1. Purpose

This document records the observed URL-state behavior of Zillow's Sale Home Size filter. It covers minimum-only, maximum-only, and combined minimum-and-maximum selections.

The evidence uses captured source URLs, independently prepared expected outputs, adapter-generated actual outputs, and automated fixture tests.

## 2. Scenario inventory

There are **33 scenarios** across three groups:

| Group | Scenarios | Coverage |
|---|---:|---|
| `min-only` | 16 | No Min plus 15 numeric minimum values |
| `max-only` | 16 | No Max plus 15 numeric maximum values |
| `min-and-max` | 1 | Minimum 500 and maximum 7,500 |
| **Total** | **33** | |

The 15 numeric values used in each single-bound group are:

`500`, `750`, `1000`, `1250`, `1500`, `1750`, `2000`, `2250`, `2500`, `2750`, `3000`, `3500`, `4000`, `5000`, and `7500`.

## 3. Observed URL-state mappings

### 3.1 Minimum size

Selecting a minimum value stores it under `filterState.sqft.min`.

Example: minimum 1,000 square feet.

```json
{
  "sqft": {
    "min": 1000
  }
}
```

For `min-only/no-min`, the entire `sqft` key is omitted from `filterState`.

### 3.2 Maximum size

Selecting a maximum value stores it under `filterState.sqft.max`.

Example: maximum 2,500 square feet.

```json
{
  "sqft": {
    "max": 2500
  }
}
```

For `max-only/no-max`, the entire `sqft` key is omitted from `filterState`.

### 3.3 Combined minimum and maximum

The combined scenario captures a minimum of 500 and a maximum of 7,500 square feet.

```json
{
  "sqft": {
    "max": 7500,
    "min": 500
  }
}
```

JSON object key order is not semantically significant.

## 4. No Min and No Max behavior

The captured No Min and No Max states both omit the complete `sqft` property.

An unset bound is not represented as:

- `null`
- `0`
- An empty string
- An empty `sqft` object

This omitted-key behavior is preserved in the expected outputs and checked by the fixture tests.

## 5. Evidence structure

Each of the 33 scenario directories contains:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — expected route and decoded search state, independently prepared from the source URL.
- `fixture/actual_output.json` — actual route and state extracted from the source URL through the shared adapter.

The actual-output generator uses:

`filter/functions/url_state_adapter.py`

Specifically, it uses `extract_search_query_state` to extract the URL state.

### Test methodology

1. Capture the source URL for each scenario.
2. Parse the source URL independently to prepare the expected output.
3. Pass the source URL through the shared URL-state adapter to generate the actual output.
4. Run fixture tests to validate the route, URL state, output presence, and expected-versus-actual equality.
5. Audit all 33 JSON pairs.

The expected and actual outputs are separate artifacts, allowing the adapter's extraction behavior to be checked against independently prepared expectations.

## 6. Test results

**363 tests passed in 3.68 seconds.**

Expected-versus-actual comparison:

| Result | Count |
|---|---:|
| Scenarios checked | 33 |
| JSON comparisons matched | 33 |
| JSON comparisons failed | 0 |

**All 33 of 33 expected-output JSON files matched their corresponding adapter-generated actual-output JSON files.**

## 7. Limitations

- This evidence confirms the URL states captured for these 33 scenarios. It does not establish every possible Home Size option Zillow may expose.
- The available HTML snapshot, `docs/sale/html_snippets/home_size.html`, confirms the observed minimum-size control and some visible minimum options. It does not independently establish the complete maximum-selector option set.
- URL-state evidence does not prove listing-result eligibility, result counts, or Zillow's interpretation in every search context.
- Zillow's interface and URL serialization may change. These findings describe the captured evidence and should be revalidated if live behavior changes.
- All 33 captured scenarios use the Sale route `/homes/for_sale/`.

## 8. Reproduction

From the repository root:

```powershell
Set-Location .\docs\sale\evidence\home-size
python .\create_expected_output.py
python .\generate_outputs.py
python -m pytest .\test_fixture.py -v
```

The generators are intended to preserve existing expected and actual output files. If an output already exists, inspect it rather than deleting or replacing it automatically.