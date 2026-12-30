# Sale Views Filter Evidence

## 1. Overview

This folder documents the observed Zillow URL-state behavior for the **Views** filter on the Sale search page.

The evidence covers four independent view options:

- City
- Mountain
- Park
- Water

The captured scenarios test each option individually and every possible non-empty combination of the four options.

**Total scenarios: 15**

The purpose of this evidence is to establish how Zillow serializes selected view filters into the `searchQueryState` URL parameter and to verify that the shared URL-state adapter reproduces the captured state.

## 2. HTML Evidence

Source HTML snippet:

`docs/sale/html_snippets/views.html`

The HTML contains a fieldset labelled `Views` with four independent toggle cards.

| UI option | HTML aria-label | URL key |
|---|---|---|
| City | City | `cityv` |
| Mountain | Mountain | `mouv` |
| Park | Park | `parkv` |
| Water | Water | `watv` |

Each option is represented by an independent toggle control.

The supplied HTML snapshot shows the controls with `aria-pressed="false"`. The captured URL scenarios provide the evidence for the selected-state serialization described below.

## 3. Observed URL-State Behavior

All captured URLs use the Sale route:

`/homes/for_sale/`

### Selected options

A selected view option is serialized inside `filterState` using:

```json
{
  "cityv": {
    "value": true
  }
}
```

The corresponding key changes according to the selected option.

| Option | URL key | Observed selected value |
|---|---|---|
| City | `cityv` | `{"value": true}` |
| Mountain | `mouv` | `{"value": true}` |
| Park | `parkv` | `{"value": true}` |
| Water | `watv` | `{"value": true}` |

### Unselected options

Unselected view keys are omitted from `filterState`.

They are not represented as:

- `false`
- `null`
- Empty objects
- Empty strings

For example, when only City is selected, the view-related state contains `cityv`, while `mouv`, `parkv`, and `watv` are absent.

### Combined selections

When multiple options are selected, each selected key appears independently in `filterState` with the value:

```json
{"value": true}
```

The captured URLs confirm that the selected view keys can coexist.

## 4. Scenario Coverage

Four individual scenarios and eleven combination scenarios were captured.

### Individual selections

| Scenario folder | Selected option | URL key |
|---|---|---|
| `city/` | City | `cityv` |
| `mountain/` | Mountain | `mouv` |
| `park/` | Park | `parkv` |
| `water/` | Water | `watv` |

### Two-option combinations

| Scenario folder | Selected options |
|---|---|
| `combinations/city+mountain/` | City + Mountain |
| `combinations/city+park/` | City + Park |
| `combinations/city+water/` | City + Water |
| `combinations/mountain+park/` | Mountain + Park |
| `combinations/mountain+water/` | Mountain + Water |
| `combinations/park+water/` | Park + Water |

### Three-option combinations

| Scenario folder | Selected options |
|---|---|
| `combinations/city+mountain+park/` | City + Mountain + Park |
| `combinations/city+mountain+water/` | City + Mountain + Water |
| `combinations/city+park+water/` | City + Park + Water |
| `combinations/mountain+park+water/` | Mountain + Park + Water |

### Four-option combination

| Scenario folder | Selected options |
|---|---|
| `combinations/city+mountain+park+water/` | City + Mountain + Park + Water |

### Coverage summary

| Selection size | Number of scenarios |
|---|---:|
| One option | 4 |
| Two options | 6 |
| Three options | 4 |
| Four options | 1 |
| **Total** | **15** |

This covers all non-empty combinations of four independent options:

\[
2^4 - 1 = 15
\]

No all-unselected baseline URL was included in the supplied scenario captures.

## 5. Evidence Folder Structure

```text
views/
├── README.md
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
│
├── city/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── mountain/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── park/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── water/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── combinations/
    ├── city+mountain/
    ├── city+park/
    ├── city+water/
    ├── mountain+park/
    ├── mountain+water/
    ├── park+water/
    ├── city+mountain+park/
    ├── city+mountain+water/
    ├── city+park+water/
    ├── mountain+park+water/
    └── city+mountain+park+water/
```

Each scenario directory contains:

| File | Purpose |
|---|---|
| `source_url.txt` | Captured Zillow source URL |
| `expected_output.json` | Expected state extracted from the captured source URL |
| `fixture/actual_output.json` | Actual state generated through the shared URL-state adapter |

## 6. Shared URL-State Adapter

The actual outputs are generated using:

`filter/functions/url_state_adapter.py`

The adapter function used is:

```python
extract_search_query_state(source_url)
```

The adapter extracts the `searchQueryState` JSON object from each captured Zillow URL.

The expected output is derived independently from the source URL. The actual output is generated through the shared adapter.

The fixture tests compare these outputs as parsed JSON objects rather than comparing raw URL strings.

## 7. Test Coverage

The test suite is implemented in:

`test_fixture.py`

It verifies:

1. All 15 source URLs exist and are valid.
2. Each source URL uses the expected Sale route and contains exactly one `searchQueryState` parameter.
3. All expected JSON files exist and match their source URL states.
4. All actual JSON files exist and match their expected outputs.
5. The shared adapter produces states matching the expected outputs.
6. All 15 non-empty view combinations are documented.
7. Shared geographic and map state remains consistent across scenarios.
8. Each scenario contains exactly its intended selected view keys.
9. No duplicate combination definitions exist.

### Latest test result

```text
64 passed in 4.11s
```

| Test group | Checks |
|---|---:|
| Source URL validation | 15 |
| Expected output validation | 15 |
| Actual output validation | 15 |
| Adapter output validation | 15 |
| Combination coverage | 1 |
| Shared state consistency | 1 |
| Selected-view counts | 1 |
| Duplicate combination definitions | 1 |
| **Total** | **64** |

## 8. Running the Evidence Scripts

Run from the Views evidence directory:

```powershell
cd C:\upwork\zillow\docs\sale\evidence\views
```

Create expected outputs:

```powershell
python .\create_expected_outputs.py
```

Generate actual adapter outputs:

```powershell
python .\generate_outputs.py
```

Run the fixture tests:

```powershell
python -m pytest .\test_fixture.py -v
```

Both output-generation scripts protect existing non-empty files. Use `--overwrite` only when intentionally replacing existing outputs.

## 9. Evidence Conclusions

The captured Sale Views scenarios establish the following behavior:

- City uses `cityv`.
- Mountain uses `mouv`.
- Park uses `parkv`.
- Water uses `watv`.
- Every selected option is represented by `{"value": true}`.
- Unselected view keys are omitted.
- Multiple selected view options coexist in the same `filterState`.
- All 15 non-empty combinations have captured evidence.
- The shared URL-state adapter reproduces the expected JSON output for all 15 scenarios.

The fixture suite completed successfully with **64 passed tests**.

## 10. Scope and Limitations

This evidence documents the observed URL-state behavior of the Sale Views filter.

It does not establish:

- The behavior of the Rent or Sold search routes.
- The behavior of other Sale filters.
- An all-unselected baseline URL.
- Whether Zillow uses additional internal state not represented in the captured URLs.
- Live search-result behavior or the properties returned by Zillow.

The evidence is limited to the supplied HTML snapshot, captured source URLs, generated JSON outputs, and fixture tests.

---

**Evidence category:** Sale  
**Filter:** Views  
**Canonical route:** `/homes/for_sale/`  
**Scenario count:** 15  
**Latest fixture result:** 64 passed in 4.11s