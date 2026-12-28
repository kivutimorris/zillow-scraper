# G9 Sold — Views Filter Evidence

**Evidence ID:** `G9-SOLD-MORE-FILTERS-VIEWS-1.0`  
**Route:** `/homes/recently_sold/`  
**Status:** Complete  
**Automated tests:** 122 passed

## 1. Purpose

This evidence suite documents how Zillow's Sold search URL represents the Views filter.

It verifies the URL-state keys for four view options, both individually and in combinations, using independently recorded source URLs and expected JSON outputs.

## 2. Filter keys

| View option | URL-state key |
|---|---|
| City | `cityv` |
| Mountain | `mouv` |
| Park | `parkv` |
| Water | `watv` |

Each selected option is represented as:

```json
{
  "value": true
}
```

Unselected options are omitted from the extracted target-filter state.

## 3. Evidence scenarios

The evidence contains 15 scenarios:

| Scenario group | Number |
|---|---:|
| Individual views | 4 |
| Two-view combinations | 6 |
| Three-view combinations | 4 |
| All four views | 1 |
| **Total** | **15** |

### Individual views

- `city`
- `mountain`
- `park`
- `water`

### Two-view combinations

- `combination/city-and-mountain`
- `combination/city-and-park`
- `combination/city-and-water`
- `combination/mountain-and-park`
- `combination/mountain-and-water`
- `combination/park-and-water`

### Three-view combinations

- `combination/city-and-mountain-and-park`
- `combination/city-and-mountain-and-water`
- `combination/city-and-park-and-water`
- `combination/mountain-and-park-and-water`

### All four views

- `combination/all-four`

## 4. Evidence structure

Each scenario contains its recorded source URL and independently defined expected output.

```text
views/
├── README.md
├── conftest.py
├── generate_outputs.py
├── test_fixture.py
├── city/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── mountain/
├── park/
├── water/
└── combination/
    ├── city-and-mountain/
    ├── city-and-park/
    ├── city-and-water/
    ├── mountain-and-park/
    ├── mountain-and-water/
    ├── park-and-water/
    ├── city-and-mountain-and-park/
    ├── city-and-mountain-and-water/
    ├── city-and-park-and-water/
    ├── mountain-and-park-and-water/
    └── all-four/
```

Each scenario directory follows the same three-file evidence pattern.

## 5. Extraction scope

The extraction verifies only the four Views filter keys:

- `cityv`
- `mouv`
- `parkv`
- `watv`

Other URL-state properties, including geographic bounds, map state, property-type flags, and unrelated filters, are outside this evidence suite's scope.

All scenarios use the Sold route:

```text
/homes/recently_sold/
```

The shared URL-state adapter is used to decode the `searchQueryState` from each source URL.

## 6. Validation

The evidence validation checks that:

1. Each scenario has a recorded source URL.
2. The extracted state contains the expected Views selections.
3. Selected flags are represented as Boolean `true` values.
4. Unselected Views keys are not incorrectly included.
5. Combined selections preserve every selected view.
6. Actual extracted JSON matches the independently defined expected JSON.

## 7. Test results

The automated test suite completed successfully:

```text
122 passed in 0.84s
```

The separate manual comparison of expected and actual JSON also confirmed matches across all 15 scenarios.

## 8. Conclusion

The evidence confirms the observed URL-state representation for the four Zillow Sold Views filters and their tested combinations.

The Views evidence suite is complete for the documented scenarios and is ready to serve as a reference for future filter implementation and regression testing.