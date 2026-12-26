# Rent Views Filter Evidence

## Evidence ID

`G9-RENT-VIEWS-1.0`

## Status

**VALIDATED**

The individual Views filter captures have been generated and validated against their source Zillow URLs.

## 1. Purpose

This evidence set documents the URL-state behavior of the Views filters available in Zillow's Rent search.

It captures the individual filter selections for:

- City view
- Mountain view
- Park view
- Water view

The purpose is to establish the exact URL-state keys and values associated with each selection using captured Zillow URLs.

This evidence is limited to observed URL behavior. It does not establish application-level implementation or behavior for combinations that have not been captured.

## 2. Evidence Structure

```text
views/
├── README.md
├── generate_outputs.py
├── conftest.py
├── test_fixture.py
├── city/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── mountain/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── park/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
├── water/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
└── combinations/
```

Each individual scenario contains:

- `source_url.txt` — captured Zillow URL for the selected filter.
- `expected_output.json` — expected, scenario-scoped URL-state output.
- `fixture/actual_output.json` — generated output extracted from the captured URL.

The `combinations/` directory is reserved for future combination evidence.

## 3. Captured Scenarios

Four individual Views filter scenarios were captured.

| Scenario | URL-state key | Captured value | Route |
|---|---|---|---|
| City | `cityv` | `true` | `/homes/for_rent/` |
| Mountain | `mouv` | `true` | `/homes/for_rent/` |
| Park | `parkv` | `true` | `/homes/for_rent/` |
| Water | `watv` | `true` | `/homes/for_rent/` |

All four captured scenarios use the same Rent search route.

## 4. Observed URL-State Keys

The following URL-state keys were confirmed directly from the captured Zillow URLs:

| Key | Meaning in this evidence set |
|---|---|
| `cityv` | City view |
| `mouv` | Mountain view |
| `parkv` | Park view |
| `watv` | Water view |

Each observed key has this structure:

```json
{
  "value": true
}
```

The evidence confirms the presence and boolean value of each key in its corresponding individual scenario.

It does not establish whether these keys can be combined, whether they depend on other filters, or whether they have additional behavior under other search conditions.

## 5. Shared URL-State Fields

The captured Zillow URLs also contain shared or default search-state fields, including:

- `sort`
- `fsba`
- `fsbo`
- `nc`
- `cmsn`
- `auc`
- `fore`
- `pmf`
- `pf`
- `fr`

These fields are not part of the Views-specific evidence output.

The generator intentionally scopes each output to the recognized Views key for that scenario. This keeps the evidence focused on the filter being investigated and prevents unrelated shared search-state fields from being treated as Views behavior.

## 6. Combination Evidence

**Status: NOT OBSERVABLE**

The `combinations/` directory is currently reserved for future evidence.

No captured combination URLs are included in this evidence set.

Consequently, this evidence does not establish:

- Whether City, Mountain, Park, and Water can be selected together.
- Whether any pair or group of these filters is mutually exclusive.
- Whether selecting one view changes or removes another view.
- Whether combinations cause a route change.
- Whether combinations require additional URL-state fields.
- Whether an empty or unselected Views state has a particular URL representation.

No combination behavior should be inferred from the individual captures.

Combination behavior must remain unverified until actual Zillow URLs have been captured and tested.

## 7. Output Generation

The `generate_outputs.py` script:

1. Discovers scenarios by locating `source_url.txt` files.
2. Reads each captured Zillow URL.
3. Validates the HTTPS scheme and allowed Zillow hostname.
4. Validates the expected Rent route.
5. Extracts the URL search state using:

   `filter.functions.url_state_adapter.extract_search_query_state`

6. Reads the decoded `filterState` object.
7. Selects only the recognized Views keys.
8. Requires exactly one recognized Views key per individual scenario.
9. Validates that the selected key has the value `{"value": true}`.
10. Writes the scenario-scoped output to `fixture/actual_output.json`.

Output generation uses a temporary file followed by an atomic replacement.

Existing actual output files are preserved. The generator skips an existing output rather than overwriting it.

## 8. Output Format

Each actual output follows this structure:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "cityv": {
      "value": true
    }
  }
}
```

The example illustrates the City scenario. The other scenarios use their corresponding captured keys.

The output preserves the observed route and the scoped filter-state structure.

## 9. Validation

Validation is performed using `test_fixture.py` and the shared fixtures in `conftest.py`.

The tests verify:

- Scenario source URL files exist.
- Expected output files exist.
- Actual output files exist.
- Source URLs use the expected Rent route.
- Source URLs contain the expected scenario-specific URL-state key.
- Expected outputs use the expected route.
- Actual outputs use the expected route.
- Expected outputs contain only the scenario-specific Views key.
- Actual outputs contain only the scenario-specific Views key.
- Captured filter values are boolean `true`.
- Generated actual outputs match expected outputs exactly.

### Test Results

Command:

```powershell
python -m pytest . -v
```

Result:

```text
collected 48 items

48 passed in 0.53s
```

Python compilation command:

```powershell
python -m py_compile .\generate_outputs.py .\conftest.py .\test_fixture.py
```

Result: Completed successfully with no compilation errors.

### Validation Summary

| Validation item | Result |
|---|---:|
| Individual scenarios | 4 |
| Source URLs | 4 |
| Expected outputs | 4 |
| Actual outputs | 4 |
| Tests collected | 48 |
| Tests passed | 48 |
| Tests failed | 0 |
| Python compilation | Passed |

## 10. Implementation Boundary

This evidence set documents observed Zillow Rent Views URL-state behavior only.

It does not authorize or implement changes to:

- The main Zillow URL builder.
- Shared URL-state adapters.
- Sale filter behavior.
- Sold filter behavior.
- Rent application filter integration.
- GUI filter configuration.
- Filter combination logic.

Any future implementation must use the captured evidence and the approved project architecture.

Uncaptured behavior must not be assumed or implemented as though it were verified.

## 11. Evidence Limitations

The current evidence set covers four individual Views selections only.

The following remain unverified:

- Views filter combinations.
- Views no-selection baseline.
- Mutual exclusivity between Views options.
- Dependencies on other Rent filters.
- Any additional URL-state changes caused by combinations.
- Behavior under different search conditions.

These limitations should be revisited only when additional source URLs and corresponding outputs have been captured.

---

**Evidence ID:** `G9-RENT-VIEWS-1.0`  
**Status:** `VALIDATED`  
**Scope:** Zillow Rent — Views filters  
**Individual scenarios:** 4  
**Validation:** 48 passed, 0 failed  
**Combination evidence:** `NOT OBSERVABLE`