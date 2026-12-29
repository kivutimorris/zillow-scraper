# G6 Sale Property Type Evidence

**Document ID:** G6-SALE-PROPERTY-TYPE-1.0  
**Status:** Verified  
**Category:** Sale  
**Evidence type:** URL-state fixtures and adapter integration tests

## 1. Purpose

This evidence set documents how Zillow represents Sale property-type selections in the `searchQueryState` URL.

It establishes the observed route and property-type filter-state structure for eight scenarios. The fixtures preserve the exact observed distinction between explicit Boolean `false` values and absent filter keys.

## 2. Scope

The evidence covers these eight scenarios:

| Scenario | Directory |
|---|---|
| All | `all/` |
| Houses | `houses/` |
| Townhomes | `townhomes/` |
| Multi-family | `multi-family/` |
| Condos-Co-ops | `condos-co-ops/` |
| Lots-Land | `lots-land/` |
| Apartments | `apartments/` |
| Manufactured | `manufactured/` |

All captured scenarios use the route:

`/homes/for_sale/`

## 3. Observed Property-Type Flags

The following table records the property-type keys observed in each source URL. Every listed key has the nested structure:

```json
{
  "value": false
}
```

| Scenario | Observed keys |
|---|---|
| All | None |
| Houses | `tow`, `mf`, `land`, `manu`, `apa`, `con`, `apco` |
| Townhomes | `apa`, `con`, `apco`, `sf`, `land`, `manu`, `mf` |
| Multi-family | `tow`, `apa`, `con`, `apco`, `sf`, `land`, `manu` |
| Condos-Co-ops | `sf`, `tow`, `mf`, `land`, `manu`, `apa` |
| Lots-Land | `tow`, `mf`, `manu`, `apa`, `con`, `apco`, `sf` |
| Apartments | `sf`, `tow`, `mf`, `con`, `land`, `manu` |
| Manufactured | `tow`, `mf`, `apa`, `con`, `apco`, `sf`, `land` |

**Important:** These are observed URL states, not inferred semantic mappings. The evidence preserves the values exactly as captured. It does not infer that an absent key is equivalent to an explicit `false` value.

## 4. Evidence Structure

Each scenario directory contains:

```text
scenario/
├── source_url.txt
├── expected_output.json
└── fixture/
    └── actual_output.json
```

- `source_url.txt` contains the captured Zillow URL.
- `expected_output.json` contains the independently defined normalized expected state.
- `fixture/actual_output.json` contains the output generated using the shared URL-state adapter.

The evidence is maintained separately for each scenario.

## 5. Normalized Output Contract

Each normalized output contains:

- `route`: the observed URL route.
- `filter_state`: only the observed property-type filter entries.

Example for the `all` scenario:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {}
}
```

Example for a scenario with observed property-type flags:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "tow": {
      "value": false
    },
    "mf": {
      "value": false
    }
  }
}
```

The examples are illustrative; each scenario's complete fixture preserves its own observed keys.

### Excluded state

The source URLs also contain unrelated state, including:

- `baths.min`
- `sort.value`

These values are deliberately excluded from this property-type evidence set because they are outside its scope.

## 6. Shared Adapter

Actual outputs are generated through:

`filter/functions/url_state_adapter.py`

The shared function used is:

`extract_search_query_state(url)`

The adapter extracts and decodes the URL's `searchQueryState`. It does not interpret or normalize property-type flags.

The shared adapter was not modified as part of this evidence work.

## 7. Test Coverage

The test suite is:

`test_fixture.py`

It validates:

- Scenario source URL existence.
- Expected output existence and structure.
- Actual output existence and structure.
- Expected route values.
- Observed property-type keys.
- Preservation of nested Boolean `false` values.
- Exclusion of unrelated filter-state keys.
- Equality between expected and actual normalized outputs.

### Verification result

```text
72 passed in 0.65s
```

All eight scenarios have generated actual outputs, and each actual output was independently compared with its expected output.

**Result:** All eight scenario fixtures match.

## 8. Evidence Integrity Rules

1. Preserve original `source_url.txt` captures.
2. Do not replace absent keys with explicit `false` values.
3. Preserve nested `{"value": false}` structures.
4. Do not include unrelated filters in normalized property-type output.
5. Do not overwrite existing expected or actual outputs unless explicitly authorized.
6. Keep expected-output generation independent from actual-output extraction.
7. Do not modify the shared URL-state adapter to accommodate this evidence set.

## 9. Completion

The Sale Property Type evidence set covers eight observed scenarios.

The expected and actual normalized outputs match across all eight scenarios, and the test suite reports 72 passing tests.

**Evidence status: VERIFIED**