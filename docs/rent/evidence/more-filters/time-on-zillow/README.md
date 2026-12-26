
@'
# G9-RENT-TIME-ON-ZILLOW-1.0

**Status:** VALIDATED  
**Date:** 2026-12-26  
**Category:** Rent — Time on Zillow

## 1. Purpose

This evidence package documents the observed Zillow Rent URL-state behavior for the Time on Zillow filter.

It records the URL-state representation for the available time ranges and the Any selection.

## 2. Confirmed URL-state mapping

The confirmed filter key is:

`filterState.doz`

| UI selection | URL-state representation |
|---|---|
| Any | `doz` omitted |
| 1 day | `"1"` |
| 7 days | `"7"` |
| 14 days | `"14"` |
| 30 days | `"30"` |
| 90 days | `"90"` |
| 6 months | `"6m"` |
| 12 months | `"12m"` |
| 24 months | `"24m"` |
| 36 months | `"36m"` |

All captured duration values are strings, including numeric-looking day values.

The Any capture omits `doz`. It does not encode the selection as `false`, `null`, or an empty object.

## 3. Route

All ten captured scenarios use:

`/homes/for_rent/`

No route transition was observed in this evidence set.

## 4. Scenario inventory

Ten scenarios are included:

- `any`
- `1-day`
- `7-days`
- `14-days`
- `30-days`
- `90-days`
- `6-months`
- `12-months`
- `24-months`
- `36-months`

Each scenario contains:

- `source_url.txt`
- `expected_output.json`
- `fixture/actual_output.json`

## 5. Output schema

The normalized output contains the route and only the filter-specific state.

Example for 7 days:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {
    "doz": {
      "value": "7"
    }
  }
}
```

For Any:

```json
{
  "route": "/homes/for_rent/",
  "filter_state": {}
}
```

Unrelated shared URL flags and geographic state are intentionally excluded.

## 6. Generation

`generate_outputs.py` uses the shared project URL-state adapter:

`filter.functions.url_state_adapter.extract_search_query_state`

The generator:

- Validates HTTPS and the Zillow hostname.
- Requires the Rent route.
- Requires exactly one `searchQueryState` query parameter.
- Extracts URL state through the shared adapter.
- Validates the observed `doz` value or omission.
- Scopes output to `doz`.
- Writes output atomically.
- Preserves existing populated actual-output files.

`create_expected_outputs.py` creates expected scenario fixtures independently of adapter-generated actual outputs and preserves existing populated files.

## 7. Test coverage

Run from this directory:

```powershell
python -m pytest . -v
```

Latest verified result:

`60 passed in 0.49s`

The tests cover:

- Source URL validity.
- Adapter extraction of the expected state.
- Expected fixture contents.
- Actual output existence and contents.
- Expected/actual equality.
- Filter-specific output scoping.
- String value preservation.
- Omission of `doz` for Any.

Python syntax validation:

```powershell
python -m py_compile .\generate_outputs.py .\create_expected_outputs.py .\conftest.py .\test_fixture.py
```

## 8. Evidence limitations

This package documents only the ten captured scenarios.

It does not establish:

- Behavior for combinations with other Rent filters.
- Behavior for uncaptured values or ranges.
- Additional filter dependencies or interactions.
- Behavior on Sale or Sold routes.
- Application implementation requirements beyond the captured URL-state contract.

No application or shared-adapter changes are authorized by this evidence package.

## 9. Privacy

The source URL fixtures are limited to captured filter state and associated URL context.

Do not add browser logs, account identifiers, authentication data, or unrelated personal information to this package.
'@ | Set-Content -LiteralPath ".\README.md" -Encoding UTF8
