# Sale Price Filter Evidence

**Evidence ID:** `G6-SALE-PRICE-1.0`  
**Version:** `1.0`  
**Status:** Complete for the three captured scenarios  
**Property category:** Sale  
**Zillow route:** `/homes/for_sale/`

## 1. Purpose

This evidence documents how Zillow encodes minimum and maximum property-price selections in the `searchQueryState` URL state for Sale searches.

It provides independently authored expected outputs, adapter-generated actual outputs, and automated fixture tests.

The evidence is limited to the three scenarios captured in this directory.

## 2. Observed scenarios

| Scenario | Minimum | Maximum | Observed `filterState.price` |
|---|---:|---:|---|
| `max-only` | Not selected | 10,000 | `{"max": 10000}` |
| `min-only` | 10,000 | Not selected | `{"min": 10000}` |
| `min-and-max` | 5,000 | 10,000 | `{"max": 10000, "min": 5000}` |

### Observations

1. A maximum-only selection produces the `max` key.
2. A minimum-only selection produces the `min` key.
3. Selecting both boundaries produces both keys.
4. Price values are JSON numbers, not strings.
5. An unselected boundary is omitted rather than represented by `null`.
6. All three captured URLs use `/homes/for_sale/`.

## 3. Directory structure

```text
price/
├── README.md
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── max-only/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── min-only/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── min-and-max/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 4. Output schema

Each expected and actual output contains the route and the scoped price filter state.

Example for `max-only`:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "price": {
      "max": 10000
    }
  }
}
```

The other scenarios retain their respective observed price values and keys.

Unrelated URL state is intentionally excluded from these filter-specific outputs.

## 5. Source evidence

Each scenario contains an original `source_url.txt` captured from Zillow.

The source URL is the evidence for the observed filter selection. The expected output is independently authored from that observation.

The source captures are retained and are not modified by the generation scripts.

## 6. Actual-output extraction

The actual-output generator uses the shared URL-state adapter:

```python
from filter.functions.url_state_adapter import extract_search_query_state
```

The adapter extracts the decoded `searchQueryState` from the original Zillow URL.

The generator then scopes the extracted state to:

- The observed URL route.
- `filterState.price`.

The generator does not use the expected output as its extraction input.

## 7. Generation commands

Run these commands from the repository root:

```powershell
python .\docs\sale\evidence\price\create_expected_outputs.py
python .\docs\sale\evidence\price\generate_outputs.py
```

### Overwrite behavior

Both scripts skip existing populated output files by default.

To intentionally regenerate existing expected outputs:

```powershell
python .\docs\sale\evidence\price\create_expected_outputs.py --overwrite
```

To intentionally regenerate existing actual outputs:

```powershell
python .\docs\sale\evidence\price\generate_outputs.py --overwrite
```

Original source captures are not overwritten by either command.

## 8. Automated tests

Run the tests from the evidence directory:

```powershell
cd C:\upwork\zillow\docs\sale\evidence\price
python -m pytest -v
```

The test suite checks:

1. Each scenario has a non-empty source URL.
2. Each expected output exists.
3. Each actual output exists.
4. Each expected route is correct.
5. Each expected price state matches its scenario.
6. Each actual output matches its expected output.
7. Each actual price state matches the documented scenario.

### Recorded verification

```plaintext
collected 21 items

21 passed in 0.19s
```

**Result:** All 21 checks passed in the recorded local execution.

## 9. Scope and limitations

This evidence establishes the observed URL-state behavior for:

- Maximum price only.
- Minimum price only.
- Minimum and maximum price together.

It does not establish:

- The behavior of clearing a price filter.
- The behavior of an unrestricted or unselected price filter.
- Other price values or boundary conditions.
- The behavior of search results after applying these filters.
- The full application's price-filter integration.

Additional scenarios require their own source captures and independently reviewed expected outputs.

## 10. Completion

The three captured Sale price scenarios have:

- Original source URLs.
- Independently authored expected outputs.
- Adapter-generated actual outputs.
- Automated fixture comparisons.

**Evidence status:** Complete for the three documented scenarios.
