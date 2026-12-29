# Sale Tours Filter Evidence

**Document ID:** G8-SALE-TOURS-1.0  
**Status:** Evidence captured and fixture tests passing  
**Category:** Sale  
**Evidence location:** `docs/sale/evidence/tours/`

## 1. Scope

This document records the observed Zillow URL-state behavior for the three Tours controls on the Sale property search page.

The evidence covers:

1. Must have open house
2. 3D tour
3. Must have Showcase

The purpose is to establish a reproducible reference for how these controls are represented in Zillow's captured search URLs, including their filter-state keys and route behavior.

This evidence is limited to the Tours filter group. Unrelated search filters and geographic state are outside the scope of the expected-output comparisons.

## 2. Source controls

The captured HTML reference is:

`docs/sale/html_snippets/tours.html`

The three controls are:

| Control label | HTML control ID | URL-state key |
|---|---|---|
| Must have open house | `homeTours_isOpenHousesOnly` | `open` |
| 3D tour | `homeTours_is3dHome` | `3d` |
| Must have Showcase | `homeTours_isShowcase` | `shwcs` |

The HTML reference establishes the control labels and identifiers. The captured Zillow URLs establish the observed URL-state representation.

## 3. Observed URL-state behavior

### 3.1 Filter keys

| Filter key | Selected representation | Unselected representation |
|---|---|---|
| `open` | `{"value": true}` | Omitted |
| `3d` | `{"value": true}` | Omitted |
| `shwcs` | `{"value": true}` | Omitted |

All three selected states use Boolean `true` values.

### 3.2 Route behavior

The observed route behavior is:

| Condition | Route |
|---|---|
| Open house not selected | `/homes/for_sale/` |
| Open house selected | `/homes/for_sale/1_open/` |

The `3d` and `shwcs` selections do not independently change the route in the captured evidence.

When combined with Open house, the route remains `/homes/for_sale/1_open/`.

## 4. Captured scenarios

Eight scenarios were captured to cover the unselected state, each individual selection, each pairwise combination, and the all-selected state.

| Scenario | `open` | `3d` | `shwcs` | Expected route |
|---|---|---|---|---|
| `none` | OMITTED | OMITTED | OMITTED | `/homes/for_sale/` |
| `open-house` | `true` | OMITTED | OMITTED | `/homes/for_sale/1_open/` |
| `3d-tour` | OMITTED | `true` | OMITTED | `/homes/for_sale/` |
| `showcase` | OMITTED | OMITTED | `true` | `/homes/for_sale/` |
| `open-house-and-3d-tour` | `true` | `true` | OMITTED | `/homes/for_sale/1_open/` |
| `open-house-and-showcase` | `true` | OMITTED | `true` | `/homes/for_sale/1_open/` |
| `3d-tour-and-showcase` | OMITTED | `true` | `true` | `/homes/for_sale/` |
| `all-selected` | `true` | `true` | `true` | `/homes/for_sale/1_open/` |

`OMITTED` means the corresponding key is absent from `filterState`.

## 5. Omitted-key semantics

Omission is an intentional part of the observed URL-state representation.

For an unselected Tours control, its corresponding key does not appear in `filterState`.

The following representations must not be treated as equivalent to omission:

- `false`
- `null`
- An empty object
- An empty string

For example, the `none` scenario has an empty Tours-filter subset:

```json
{
  "filter_state": {},
  "route": "/homes/for_sale/"
}
```

The Showcase-only scenario contains only the selected Showcase key:

```json
{
  "filter_state": {
    "shwcs": {
      "value": true
    }
  },
  "route": "/homes/for_sale/"
}
```

Fixture comparisons preserve this distinction.

## 6. Evidence directory structure

```text
tours/
│
├── README.md
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
│
├── none/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── open-house/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── 3d-tour/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── showcase/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── open-house-and-3d-tour/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── open-house-and-showcase/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── 3d-tour-and-showcase/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── all-selected/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

Each scenario contains:

- `source_url.txt`: Original captured Zillow URL.
- `expected_output.json`: Independently authored expected route and Tours-filter state.
- `fixture/actual_output.json`: Actual state extracted from the source URL through the shared adapter.

## 7. Adapter and fixture-test methodology

### 7.1 Expected outputs

`create_expected_outputs.py` defines expected values from the captured observations.

Before writing an expected output, it validates the source URL's route and compares the observed Tours-filter subset against the independently authored expectation.

Existing populated expected-output files are preserved unless the script is explicitly run with `--overwrite`.

### 7.2 Actual outputs

`generate_outputs.py` reads each scenario's source URL and extracts its search state through the shared URL-state adapter:

`filter/functions/url_state_adapter.py`

The generated actual output contains:

- The observed URL route.
- The subset of `filterState` containing `open`, `3d`, and `shwcs`.

Unrelated filter-state keys are excluded from this focused comparison.

Existing populated actual-output files are preserved unless the script is explicitly run with `--overwrite`.

### 7.3 Fixture tests

`test_fixture.py` verifies:

1. Every scenario has a non-empty, valid Zillow source URL.
2. Every expected output exists.
3. Every actual output exists.
4. Expected outputs match the independently authored observations.
5. Actual outputs match expected outputs.
6. The shared adapter extracts the expected Tours-filter state from each source URL.
7. Omitted keys remain omitted.

The tests compare JSON structures, preserving Boolean types and distinguishing missing keys from explicitly supplied values.

## 8. Test results

**Test command:**

```powershell
python -m pytest .\test_fixture.py -v
```

**Result:**

```text
56 passed in 0.46s
```

All eight scenarios have populated source, expected-output, and actual-output files.

The independent JSON comparison also confirmed:

```text
8/8 expected and actual JSON outputs matched.
```

No test failures were reported.

## 9. Limitations

This evidence documents captured Zillow URL-state behavior only.

It does not establish:

- Whether Zillow's live search results actually satisfy each selected Tours criterion.
- Whether every returned property has an open house, 3D tour, or Showcase designation.
- Whether Zillow applies these filters consistently across locations or at different times.
- Whether the captured URL-state behavior will remain unchanged after future Zillow updates.
- Whether the controls affect property eligibility in the same way across every Zillow search context.

The HTML snapshot identifies the controls, while the source URLs establish their captured URL-state representation. Neither alone proves live search-result eligibility.

## 10. Conclusion

The Sale Tours evidence suite covers all eight combinations of the three captured controls.

The observed state keys are:

- `open`
- `3d`
- `shwcs`

Each selected control is represented by `{"value": true}`. Unselected controls are omitted. Only the Open house selection changes the observed route to `/homes/for_sale/1_open/`.

All eight expected outputs matched their corresponding adapter-generated actual outputs, and all 56 fixture tests passed.

**Evidence status: Complete for the captured Sale Tours URL-state scenarios.**