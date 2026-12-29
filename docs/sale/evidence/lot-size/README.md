# Sale Lot Size Filter Evidence

**Evidence ID:** `G8-SALE-LOT-SIZE-1.0`  
**Category:** Sale  
**Filter:** Lot size  
**Route:** `/homes/for_sale/`

## 1. Purpose

This evidence documents how Zillow's Sale search represents minimum and maximum lot-size selections in `searchQueryState`.

It covers:

- Minimum lot-size selections.
- Maximum lot-size selections.
- Combined minimum and maximum selections.
- No Min and No Max selections.
- Omitted filter state when no lot-size constraint is applied.

This is URL-state evidence. It does not establish browser interaction behavior or scraping functionality.

## 2. HTML control evidence

Source snapshot:

`docs/sale/html_snippets/lot_size.html`

SHA-256:

`4aeffa6640057eb2724dbb77bf8490887c5d262e88fefc1cfb33836d5f06b212`

The HTML identifies two independent selectors:

| Selector | Element ID | Purpose |
|---|---|---|
| Minimum lot size | `lotSize-min` | Sets the minimum lot size |
| Maximum lot size | `lotSize-max` | Sets the maximum lot size |

Both selectors expose the same numeric values.

## 3. Available lot-size values

| Value | Displayed option |
|---:|---|
| 1,000 | 1,000 sqft |
| 2,000 | 2,000 sqft |
| 3,000 | 3,000 sqft |
| 4,000 | 4,000 sqft |
| 5,000 | 5,000 sqft |
| 7,500 | 7,500 sqft |
| 10,890 | 1/4 acre |
| 21,780 | 1/2 acre |
| 43,560 | 1 acre |
| 87,120 | 2 acres |
| 217,800 | 5 acres |
| 435,600 | 10 acres |
| 871,200 | 20 acres |
| 2,178,000 | 50 acres |
| 4,356,000 | 100 acres |

The minimum selector additionally provides **No Min**, while the maximum selector provides **No Max**. Both use the option value `-1`.

## 4. URL-state representation

The lot-size filter is represented by the `lot` object inside `filterState`.

### Minimum only

A selected minimum is represented as:

```json
{
  "lot": {
    "min": 5000
  }
}
```

### Maximum only

A selected maximum is represented as:

```json
{
  "lot": {
    "max": 43560
  }
}
```

### Minimum and maximum

When both bounds are selected:

```json
{
  "lot": {
    "min": 5000,
    "max": 43560
  }
}
```

### No minimum or maximum

When no lot-size constraint is selected, the `lot` key is omitted from `filterState`.

Do not replace an omitted `lot` key with `null`, an empty object, or a default numeric value.

## 5. Evidence scenarios

The evidence directory contains 35 scenario folders.

| Group | Scenario count | Coverage |
|---|---:|---|
| `min-only` | 16 | No Min and 15 numeric minimum values |
| `max-only` | 16 | No Max and 15 numeric maximum values |
| `min-and-max` | 3 | Three combined ranges |
| **Total** | **35** | |

### Minimum-only scenarios

`min-only/`

Includes `no-min` and the 15 numeric options.

### Maximum-only scenarios

`max-only/`

Includes `no-max` and the 15 numeric options.

### Combined scenarios

`min-and-max/`

| Scenario | Minimum | Maximum |
|---|---:|---:|
| `1000-to-4356000` | 1,000 | 4,356,000 |
| `10890-to-21780` | 10,890 | 21,780 |
| `5000-to-43560` | 5,000 | 43,560 |

## 6. Source URL audit

The source URLs were inspected by decoding their `searchQueryState` values.

The following issues were identified and must be resolved before treating the entire fixture collection as validated:

1. **`min-only/435600`**  
   The folder name indicates a minimum of 435,600, but its source URL contains `lot.min = 871200`. The source URL does not match the scenario name.

2. **`max-only/871200`**  
   Its maximum value is correct (`lot.max = 871200`), but its source URL uses `http://zillow.com` rather than the canonical `https://www.zillow.com` host.

The combined scenario `min-and-max/5000-to-43560` was corrected and rechecked. Its source URL now represents `lot.min = 5000` and `lot.max = 43560`.

## 7. Fixture structure

Each scenario should contain:

```text
scenario-name/
├── source_url.txt
├── expected_output.json
└── fixture/
    └── actual_output.json
```

- `source_url.txt` contains the captured Zillow URL.
- `expected_output.json` contains the independently defined expected route and search state.
- `fixture/actual_output.json` contains the output generated through the shared URL-state adapter.

Existing expected and actual outputs must be preserved unless an explicit overwrite is authorized.

## 8. Validation requirements

The fixture tests should verify:

1. The source URL exists.
2. The URL uses the canonical Zillow Sale route.
3. Exactly one `searchQueryState` parameter exists.
4. The decoded source state contains the expected lot-size selection.
5. The expected output exists.
6. The expected output preserves the complete source search state.
7. The expected lot-size state matches the source URL.
8. The actual output exists.
9. The actual output matches the expected output.
10. Omitted keys, explicit values, and JSON value types are preserved.

The actual output must be generated using the shared adapter:

`filter/functions/url_state_adapter.py`

## 9. Completion status

<badge color="success">Complete</badge>

- [x] HTML controls and available options inspected.
- [x] 36 scenario folders inventoried.
- [x] Minimum-only source URLs audited.
- [x] Maximum-only source URLs audited.
- [x] Combined source URLs audited.
- [x] Resolved the `min-only/435600` source mismatch.
- [x] Normalized the `max-only/871200` source URL.
- [x] Completed all 36 expected outputs.
- [x] Completed all 36 actual outputs using the shared URL-state adapter.
- [x] Ran the complete fixture test suite.
- [x] Confirmed actual outputs match expected outputs.

### Final validation results

| Validation | Result |
|---|---:|
| Total scenarios | 36 |
| Complete scenarios | 36 |
| Missing expected outputs | 0 |
| Missing actual outputs | 0 |
| Fixture tests passed | 360 |
| Fixture tests failed | 0 |

**Final result:** All 36 Sale Lot Size scenarios have complete source, expected, and actual evidence. The complete fixture test suite passed: **360 passed**.

The evidence documents Zillow URL-state behavior only; it does not establish browser interaction behavior or scraping functionality.