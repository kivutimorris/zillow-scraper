@'
# Sale — Popular Amenities Filter Evidence

**Evidence ID:** G8-SALE-POPULAR-AMENITIES  
**Status:** Complete  
**Route:** `/homes/for_sale/`

## 1. Objective

Document how Zillow represents the Sale Popular Amenities filters in `searchQueryState`.

The investigation covers three individual amenities and all four captured multi-amenity combinations.

## 2. HTML Control Evidence

**Source HTML:** `docs/sale/html_snippets/popular_amenities.html`

The Popular amenities fieldset contains three toggle-card controls:

| UI label | HTML `aria-label` | URL key |
|---|---|---|
| Must have A/C | `Must have A/C` | `ac` |
| Must have pool | `Must have pool` | `pool` |
| Waterfront | `Waterfront` | `wat` |

The supplied HTML snapshot shows `aria-pressed="false"` for all three controls. This is the captured unchecked UI state.

Selected-state URL captures provide the corresponding URL-state evidence.

## 3. Observed URL-State Mapping

| Amenity | `filterState` key | Selected representation |
|---|---|---|
| Must have A/C | `ac` | `{"value": true}` |
| Must have pool | `pool` | `{"value": true}` |
| Waterfront | `wat` | `{"value": true}` |

Selected amenities are represented by separate keys inside `filterState`.

The captured selected values are JSON Booleans (`true`), not strings.

Unselected amenity keys are omitted in the supplied source captures. No explicit false-state URL was captured, so no false-state representation is claimed.

## 4. Scenario Coverage

Seven source URL scenarios were captured and tested.

| Scenario | Selected amenities | Evidence directory |
|---|---|---|
| A/C | A/C | `a-c/` |
| Pool | Pool | `pool/` |
| Waterfront | Waterfront | `waterfront/` |
| A/C + Pool | A/C, Pool | `combinations/a-c+pool/` |
| A/C + Waterfront | A/C, Waterfront | `combinations/a-c+waterfront/` |
| Pool + Waterfront | Pool, Waterfront | `combinations/pool+waterfront/` |
| A/C + Pool + Waterfront | A/C, Pool, Waterfront | `combinations/a-c+pool+waterfront/` |

Each scenario contains:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — expected `searchQueryState` extracted from the source URL.
- `fixture/actual_output.json` — output generated using the shared URL-state adapter.

## 5. Shared Search State

All seven captured URLs use the same Sale route and geographic search state.

The following fields remain consistent across the captures:

- `pagination`
- `isMapVisible`
- `mapBounds`
- `mapZoom`
- `usersSearchTerm`
- `isListVisible`
- `listPriceActive`

The common `sort` filter is also retained.

The order of keys inside `filterState` varies between captures. JSON object equality is therefore used instead of textual key-order comparison.

## 6. Evidence Scripts

| File | Responsibility |
|---|---|
| `create_expected_outputs.py` | Extracts and validates expected outputs from source URLs |
| `generate_outputs.py` | Generates actual outputs through `extract_search_query_state` |
| `test_fixture.py` | Validates source URLs, expected outputs, actual outputs, adapter consistency, amenity states, and shared geographic state |

Both output-generation scripts refuse to overwrite existing non-empty output files unless `--overwrite` is explicitly supplied.

The source URL files are read-only inputs and are not modified by these scripts.

## 7. Test Results

**Test command:**

```powershell
python -m pytest . -v
```

**Latest result:**

```plaintext
50 passed in 0.44s
```

All seven actual output JSON files were compared with their corresponding expected output files.

**JSON comparison result: 7/7 MATCH.**

## 8. Findings

1. A/C maps to `ac`.
2. Pool maps to `pool`.
3. Waterfront maps to `wat`.
4. Each selected amenity is represented by `{"value": true}`.
5. Multiple selected amenities coexist as independent keys in `filterState`.
6. Unselected amenity keys are omitted in all supplied captures.
7. All seven scenarios preserve the shared geographic search state.
8. The shared URL-state adapter reproduces all seven captured search states exactly.

## 9. Conclusion

The Sale Popular Amenities filter behavior is documented for all seven captured scenarios.

The expected outputs, adapter-generated actual outputs, and fixture tests agree.

**Evidence status: COMPLETE.**
'@ | Set-Content -Path .\README.md -Encoding utf8
