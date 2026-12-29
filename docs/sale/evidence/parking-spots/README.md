# G8 Sale Parking Spots Evidence

**Evidence ID:** `G8-SALE-PARKING-SPOTS-1.0`  
**Category:** Sale  
**Filter:** Parking spots  
**Canonical route:** `/homes/for_sale/`

## 1. Purpose

This evidence set documents how Zillow's Sale search URL represents the Parking spots filter.

It covers five observed scenarios, their source URLs, independently authored expected outputs, adapter-generated actual outputs, and automated fixture tests.

The scope is limited to the Parking spots dropdown. The separate **Must have garage** checkbox is not included.

## 2. Scenario inventory

| Scenario | Parking spots selection | Observed `parks` state |
|---|---|---|
| `any` | Any | Key omitted |
| `1-plus` | 1+ | `{"min": 1}` |
| `2-plus` | 2+ | `{"min": 2}` |
| `3-plus` | 3+ | `{"min": 3}` |
| `4-plus` | 4+ | `{"min": 4}` |

Each scenario contains:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — independently authored expected route and search state.
- `fixture/actual_output.json` — output extracted from the source URL using the shared adapter.

## 3. Observed URL behavior

All five scenarios use the Sale route:

```text
/homes/for_sale/
```

The Parking spots selection is represented by the `parks` key inside `searchQueryState.filterState`.

### Any

When Parking spots is set to Any, the `parks` key is absent.

```json
{}
```

This represents the relevant portion of `filterState`, not the entire search state.

### Minimum parking spots

Selecting a minimum number of parking spots produces the corresponding integer `min` value:

```json
{"parks": {"min": 1}}
{"parks": {"min": 2}}
{"parks": {"min": 3}}
{"parks": {"min": 4}}
```

The observed behavior is therefore:

- Any: omit `parks`.
- 1+: `parks.min = 1`.
- 2+: `parks.min = 2`.
- 3+: `parks.min = 3`.
- 4+: `parks.min = 4`.

No maximum value was observed for these selections.

The remaining search state, including geographic bounds and unrelated filters, is preserved in the captured source URLs and corresponding JSON outputs.

## 4. HTML control evidence

The UI snapshot is:

```text
docs/sale/html_snippets/parking_spots.html
```

It identifies the Parking spots dropdown using:

```html
id="parkingSpots"
```

The dropdown contains the Any, 1+, 2+, 3+, and 4+ options.

The snapshot also contains a separate checkbox:

```html
id="hasGarage"
```

That checkbox represents a different control and is outside this evidence set.

**Evidence distinction:** The HTML snapshot confirms the UI controls and their labels. The captured Zillow URLs and their decoded `searchQueryState` values establish the observed URL behavior.

## 5. Adapter extraction

Actual outputs are generated using the shared URL-state adapter:

```text
filter/functions/url_state_adapter.py
```

The extraction script is:

```text
generate_outputs.py
```

It uses:

```python
from filter.functions.url_state_adapter import (
    extract_search_query_state,
)
```

The adapter function:

```python
extract_search_query_state(url)
```

extracts and validates the `searchQueryState` JSON from a Zillow URL.

For each scenario, the generated state is written to:

```text
<scenario>/fixture/actual_output.json
```

The extraction process does not require Parking-spots-specific logic in the shared adapter. The filter-specific expectations are checked by the evidence fixtures and tests.

## 6. Test execution

Run the tests from the project root:

```powershell
cd C:\upwork\zillow
$env:PYTHONPATH = "C:\upwork\zillow"
python -m pytest .\docs\sale\evidence\parking-spots\test_fixture.py -v
```

The reported result for this evidence set is:

```text
50 passed
```

The five actual JSON outputs were also compared with their corresponding expected outputs. All five comparisons matched.

To regenerate actual outputs:

```powershell
python .\docs\sale\evidence\parking-spots\generate_outputs.py
```

To regenerate expected outputs, use:

```powershell
python .\docs\sale\evidence\parking-spots\create_expected_outputs.py
```

Expected outputs are evidence records. Do not regenerate or overwrite them casually: review the source URLs and observations first.

## 7. Limitations

1. **Captured URL state only:** This evidence documents the URL state observed in the captured scenarios. It does not establish how Zillow will behave in future releases.
2. **No live result verification:** The tests do not establish that returned properties actually satisfy the selected parking requirement.
3. **No garage checkbox coverage:** The separate `hasGarage` control is intentionally excluded.
4. **No combined-filter coverage:** These scenarios do not establish how Parking spots interacts with other Sale filters.
5. **No broader route coverage:** Only the Sale route is covered.
6. **Adapter scope:** The shared adapter extracts URL state. The fixture tests establish whether the extracted state matches the independently authored expectations.

## 8. Evidence status

| Item | Status |
|---|---|
| Five source URL scenarios | Captured |
| Five expected JSON outputs | Created |
| Five actual JSON outputs | Generated |
| Expected/actual comparisons | 5 of 5 matched |
| Fixture tests | 50 passed |
| HTML control snapshot | Available |
| Shared adapter extraction | Verified |

**Conclusion:** The captured evidence consistently represents Parking spots as an optional `parks.min` value on the Zillow Sale route. The Any selection omits the `parks` key, while selections from 1+ through 4+ encode the corresponding integer minimum.