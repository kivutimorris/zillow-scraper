$readme = @'
# Sale — Year Built Filter Evidence

**Evidence ID:** G8-SALE-YEAR-BUILT-1.0  
**Category:** Sale  
**Filter:** Year Built  
**Route:** `/homes/for_sale/`  
**Status:** COMPLETE

## 1. Objective

Document how Zillow represents the Sale Year Built filter in `searchQueryState` when a minimum year, maximum year, or both are selected.

This evidence establishes the observed URL-state behavior for the three tested scenarios.

## 2. Scenario Coverage

| Scenario | Minimum year | Maximum year | Expected `built` state |
|---|---:|---:|---|
| `max-only` | Not set | 2023 | `{"max": 2023}` |
| `min-only` | 2003 | Not set | `{"min": 2003}` |
| `min-and-max` | 2003 | 2023 | `{"max": 2023, "min": 2003}` |

**Total scenarios: 3**

## 3. URL-State Findings

All three source URLs use the canonical Sale route:

`https://www.zillow.com/homes/for_sale/`

The Year Built filter is represented by:

`searchQueryState.filterState.built`

### Maximum year only

```json
{
  "built": {
    "max": 2023
  }
}
```

### Minimum year only

```json
{
  "built": {
    "min": 2003
  }
}
```

### Minimum and maximum years

```json
{
  "built": {
    "max": 2023,
    "min": 2003
  }
}
```

The combined source URL serializes `max` before `min`. JSON object equality does not depend on key order.

## 4. Evidence Directory

```plaintext
year-build/
│
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── README.md
│
├── max-only/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── min-and-max/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
└── min-only/
    ├── source_url.txt
    ├── expected_output.json
    └── fixture/
        └── actual_output.json
```

## 5. Evidence File Definitions

Each scenario contains:

- `source_url.txt` — captured Zillow source URL.
- `expected_output.json` — expected route and parsed search state.
- `fixture/actual_output.json` — actual output generated using the shared URL-state adapter.

The supporting scripts are:

- `create_expected_outputs.py` — creates expected outputs from the captured source URLs.
- `generate_outputs.py` — generates actual outputs using `filter.functions.url_state_adapter.extract_search_query_state`.
- `test_fixture.py` — validates source URLs, expected outputs, actual outputs, and Year Built state.

Existing populated output files are protected from accidental overwriting unless overwrite is explicitly requested.

## 6. Test Coverage

The fixture suite validates:

1. Source URL uses HTTPS.
2. Source URL uses a Zillow hostname.
3. Source URL uses the canonical Sale route.
4. Source contains a valid `searchQueryState`.
5. Source contains the expected Year Built state.
6. Expected output exists.
7. Expected route matches the source route.
8. Expected search state matches the source state.
9. Expected Year Built state is correct.
10. Actual output exists.
11. Actual output matches expected output.
12. Actual Year Built state is correct.

## 7. Test Results

**36 passed in 0.42s**

| Scenario | Expected output | Actual output | JSON comparison |
|---|---|---|---|
| `max-only` | Present | Present | PASS |
| `min-only` | Present | Present | PASS |
| `min-and-max` | Present | Present | PASS |

All three independent expected-versus-actual JSON comparisons returned `True`.

## 8. Confirmed Findings

- The Year Built filter uses `filterState.built`.
- Maximum-only selection stores `max`.
- Minimum-only selection stores `min`.
- Combined selection stores both `min` and `max`.
- All three tested scenarios retain `/homes/for_sale/`.
- Actual adapter outputs match their expected outputs exactly.

## 9. Scope and Limitations

This evidence covers only the three tested Sale Year Built scenarios.

It does not establish:

- Behavior for other year values.
- Behavior when the filter is cleared.
- Zillow's treatment of boundary years in property results.
- Whether returned properties satisfy the selected year range.
- Year Built behavior on Rent or Sold routes.

## 10. Final Status

**G8-SALE-YEAR-BUILT-1.0 — COMPLETE**

- 3 source URL captures.
- 3 expected outputs.
- 3 actual outputs.
- 3 successful JSON comparisons.
- 36 passing tests.

The documented URL-state behavior is ready for reference by the Sale filter implementation.
'@

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Join-Path $PWD "README.md"), $readme + "`n", $utf8NoBom)

Get-Item -LiteralPath ".\README.md" | Select-Object Name, Length
