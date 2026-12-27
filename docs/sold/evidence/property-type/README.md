# G9 Sold Property Type Evidence

**Evidence ID:** `G9-SOLD-PROPERTY-TYPE-1.0`  
**Status:** VALIDATED  
**Date:** 2026-12-27  
**Category:** Sold  
**Filter:** Home Type / Property Type  
**Canonical route:** `/homes/recently_sold/`

## 1. Purpose

This evidence documents how Zillow serializes the Sold search page's Home Type selections into the URL's `searchQueryState`.

It establishes the observed URL-state representation for all-selected, all-deselected, and individual property-type selections.

The evidence is intended to support a later application implementation without assuming that checkbox selection is represented by a conventional `true` value.

## 2. Source evidence

**HTML snippet:**

`docs/sold/html_snippets/property_type.html`

The HTML identifies the Home Type checkbox controls:

| Property type | HTML checkbox ID | URL-state key |
|---|---|---|
| Houses | `home-type_isSingleFamily` | `sf` |
| Townhomes | `home-type_isTownhouse` | `tow` |
| Multi-family | `home-type_isMultiFamily` | `mf` |
| Condos/Co-ops | `home-type_isCondo` | `con` |
| Lots/Land | `home-type_isLotLand` | `land` |
| Apartments | `home-type_isApartment` | `apa` |
| Manufactured | `home-type_isManufactured` | `manu` |
| Condos/Co-ops association | — | `apco` |

The HTML establishes the visible controls and their identifiers. The URL scenarios establish the actual serialization behavior.

## 3. Scenario inventory

Nine source URL scenarios were captured and validated.

| Scenario | Expected URL-state behavior |
|---|---|
| `all-selected` | All eight keys omitted |
| `all-deselected` | All eight keys explicitly false |
| `houses` | `sf` omitted; other keys false |
| `townhomes` | `tow` omitted; other keys false |
| `multi-family` | `mf` omitted; other keys false |
| `condos-co-ops` | `con` and `apco` omitted; other keys false |
| `lots-land` | `land` omitted; other keys false |
| `apartments` | `apa` and `apco` omitted; other keys false |
| `manufactured` | `manu` omitted; other keys false |

Every scenario contains:

- `source_url.txt`
- `expected_output.json`
- `fixture/actual_output.json`

## 4. Observed URL-state behavior

### 4.1 Property-type keys

The scoped property-type keys are:

```python
("sf", "tow", "mf", "con", "land", "apa", "manu", "apco")
```

### 4.2 Selected versus unselected

The observed representation is:

- A selected/default property type is represented by an omitted key.
- An unselected property type is represented by an explicit false value:

```json
{
  "sf": {
    "value": false
  }
}
```

This distinction is important. An omitted key must not be normalized into `false`, `null`, or an empty object.

### 4.3 All-selected

When all property types are selected, all eight scoped keys are omitted:

```json
{
  "route": "/homes/recently_sold/",
  "filter_state": {}
}
```

### 4.4 All-deselected

When all property types are deselected, all eight keys are present with explicit false values.

### 4.5 Individual selections

Each individual scenario retains explicit false values for the unselected options and omits the selected option's corresponding key.

Two scenarios also omit `apco`:

- `apartments`
- `condos-co-ops`

This is recorded as an observed association. The evidence does not assume that `apco` is an independent checkbox or infer additional behavior beyond the captured URLs.

## 5. Route behavior

All nine scenarios retain the canonical Sold route:

```text
/homes/recently_sold/
```

No property-type scenario in this evidence changes the route.

## 6. Generator

**File:** `generate_outputs.py`

The generator uses the shared URL-state adapter:

```python
from filter.functions.url_state_adapter import extract_search_query_state
```

It performs the following checks:

1. Reads each scenario's `source_url.txt`.
2. Validates HTTPS and the Zillow hostname.
3. Validates the expected Sold route.
4. Requires exactly one `searchQueryState` query parameter.
5. Extracts the raw search state using the shared adapter.
6. Scopes the extracted state to the eight property-type keys.
7. Validates that present property-type values are Boolean false values.
8. Compares extracted state with the independently defined expected-state manifest.
9. Writes expected and actual JSON outputs atomically.
10. Preserves existing populated output files rather than overwriting them.

The expected outputs are generated from the explicit scenario manifest, not copied from the adapter output.

## 7. Test coverage

**Files:**

- `conftest.py`
- `test_fixture.py`

The test suite verifies:

- All nine scenario directories contain their required evidence files.
- Source URLs use HTTPS and an accepted Zillow hostname.
- Every source URL uses the expected Sold route.
- Every source URL contains exactly one `searchQueryState`.
- Expected outputs match the scenario manifest.
- Actual outputs match expected outputs.
- Adapter extraction matches the expected output.
- Only the scoped property-type keys are included.
- Present values are explicitly Boolean false values.
- All-selected omits every property-type key.
- All-deselected contains every property-type key.
- Each individual scenario has the expected omitted-key set.
- `apco` is omitted in both Apartments and Condos/Co-ops scenarios.
- All scenarios retain the Sold route.

### Validation result

Command:

```powershell
python -m pytest . -v
```

Result:

```text
collected 65 items

65 passed in 0.69s
```

**Validation outcome:** PASS

## 8. Evidence limitations

This evidence documents the captured URL-state behavior only.

It does not establish:

- Whether every Zillow account or session uses identical behavior.
- Whether the `apco` association applies to other search categories.
- Whether other property-type combinations behave identically to the captured scenarios.
- Whether Zillow's internal implementation will preserve these keys indefinitely.

The HTML snippet is used to identify the visible controls. The captured source URLs remain the authority for URL-state observations.

## 9. Implementation boundary

The evidence supports implementing the following behavior in a future Sold property-type filter:

- Preserve omitted keys as omitted.
- Preserve explicit false values.
- Do not convert omission into `true`, `false`, `null`, or an empty value.
- Treat all-selected and all-deselected as distinct states.
- Preserve the observed `apco` behavior for the two relevant scenarios.
- Keep the Sold route unchanged for these scenarios.

No shared adapter or protected application files are modified by this evidence package.

## 10. Final status

**G9 Sold Property Type: VALIDATED**

- Scenarios: 9
- Expected outputs: 9
- Adapter-generated actual outputs: 9
- Tests passed: 65
- Tests failed: 0
- Canonical route verified: `/homes/recently_sold/`

The evidence package is ready for repository verification.