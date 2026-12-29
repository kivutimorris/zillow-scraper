# Sale Monthly Payment Filter Evidence

**Evidence ID:** `G6-SALE-MONTHLY-PAYMENT-1.0`  
**Version:** 1.0  
**Status:** Complete for the three captured scenarios  
**Route:** `/homes/for_sale/`  
**Target filter key:** `mcp`

## 1. Purpose

This evidence documents how Zillow represents the Sale Monthly Payment filter in the URL's `searchQueryState`.

The evidence covers three input scenarios:

- Maximum monthly payment only.
- Minimum monthly payment only.
- Minimum and maximum monthly payment together.

The target filter is `filterState.mcp`.

The listing-price filter, `filterState.price`, is separate and is not part of the expected or actual monthly-payment output.

## 2. Observed URL State

All three source URLs use the route:

`/homes/for_sale/`

The observed monthly-payment states are:

| Scenario | Observed `mcp` state |
|---|---|
| `max-only` | `{"max": 10000}` |
| `min-only` | `{"min": 1000}` |
| `min-and-max` | `{"min": 1000, "max": 10000}` |

### Important distinction

The source URLs also contain:

`"price": {"max": 10000, "min": 5000}`

This is the listing-price filter, not the monthly-payment filter.

The monthly-payment evidence specifically targets `mcp`. The unrelated `price` state is excluded from the expected and actual output files.

## 3. Evidence Directory

```text
monthly-payment/
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
├── README.md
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

## 4. Expected Output Contract

Each expected output contains:

- `route`: the captured Zillow route.
- `filter_state.mcp`: the monthly-payment state.

### Maximum only

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "mcp": {
      "max": 10000
    }
  }
}
```

### Minimum only

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "mcp": {
      "min": 1000
    }
  }
}
```

### Minimum and maximum

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "mcp": {
      "min": 1000,
      "max": 10000
    }
  }
}
```

All values are JSON numbers, not strings.

## 5. Extraction

`generate_outputs.py` uses the shared URL-state adapter:

`filter.functions.url_state_adapter.extract_search_query_state`

For each scenario, it:

1. Reads the original `source_url.txt`.
2. Validates the HTTPS Zillow host.
3. Validates the Sale route.
4. Extracts the decoded search query state.
5. Selects only `filterState.mcp`.
6. Writes `fixture/actual_output.json`.

Existing populated actual outputs are preserved unless `--overwrite` is explicitly supplied.

Run:

```powershell
python .\generate_outputs.py
```

To intentionally replace existing actual outputs:

```powershell
python .\generate_outputs.py --overwrite
```

## 6. Expected Output Generation

`create_expected_outputs.py` independently defines the expected monthly-payment states and validates them against the captured source URLs.

It checks the Zillow host, Sale route, and observed `mcp` state before writing each expected output.

Existing populated expected outputs are preserved unless `--overwrite` is explicitly supplied.

Run:

```powershell
python .\create_expected_outputs.py
```

To intentionally replace existing expected outputs:

```powershell
python .\create_expected_outputs.py --overwrite
```

## 7. Tests

Run:

```powershell
python -m pytest .\test_fixture.py -v
```

The tests cover:

- Source URL existence.
- Expected output existence.
- Actual output existence.
- Expected Sale route.
- Monthly-payment state comparison.
- Complete expected-versus-actual JSON equality.
- Isolation of the `mcp` filter in expected outputs.

### Recorded result

```plaintext
21 passed in 0.21s
```

All 21 checks passed across the three captured scenarios.

## 8. Scope and Limitations

This evidence establishes the observed URL-state representation for:

- Maximum monthly payment only.
- Minimum monthly payment only.
- Minimum and maximum monthly payment together.

It does not establish behavior for:

- No monthly-payment selection.
- Clearing previously selected monthly-payment values.
- Other monthly-payment amounts.
- Interactions with additional Sale filters.
- Zillow's internal interpretation or calculation of monthly payments.

Those behaviors require separate source captures and tests.

## 9. Evidence Integrity

The original `source_url.txt` files are retained as the source evidence.

Expected outputs are authored from the observed `mcp` states. Actual outputs are generated through the shared URL-state adapter.

The fixture tests compare the generated actual outputs against the independently authored expected outputs.

The three captured scenarios passed all 21 checks.