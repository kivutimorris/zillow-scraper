# Sale Down Payment — URL-State Evidence

**Evidence ID:** `G6-SALE-DOWN-PAYMENT-1.0`  
**Version:** 1.0  
**Category:** Sale  
**Filter:** Down Payment  
**URL-state key:** `mcdp`  
**Route:** `/homes/for_sale/`  
**Status:** Fixture tests passed

## 1. Purpose

This evidence documents how Zillow's Sale Down Payment filter is represented in the `searchQueryState` URL parameter.

It establishes the observed URL-state structure for the available Down Payment selections, including the No Down Payment option and the highest available amount.

The evidence is intended to provide a reproducible reference for implementing and testing the Sale Down Payment filter.

## 2. Evidence Structure

The evidence is organized into scenario directories.

Each scenario contains:

- `source_url.txt` — captured Zillow URL after selecting the scenario.
- `expected_output.json` — independently authored expected URL-state output.
- `fixture/actual_output.json` — output extracted from the captured URL using the shared URL-state adapter.

The evidence directory also contains:

- `create_expected_outputs.py` — validates captured URLs and creates expected outputs.
- `generate_outputs.py` — extracts actual Down Payment state from captured URLs.
- `test_fixture.py` — validates expected and actual outputs.

## 3. Observed URL-State Behavior

The Down Payment filter uses the `mcdp` key inside `filterState`.

### 3.1 No Down Payment

When No Down Payment is selected, the captured URL does not contain the `mcdp` key.

Expected state:

```json
{
  "filter_state": {}
}
```

### 3.2 Dollar Amount Selection

When a dollar amount is selected, Zillow represents it as a numeric `value` inside the `mcdp` object.

Example for $1,000:

```json
{
  "filter_state": {
    "mcdp": {
      "value": 1000
    }
  }
}
```

Example for $2,000:

```json
{
  "filter_state": {
    "mcdp": {
      "value": 2000
    }
  }
}
```

### 3.3 Highest Available Amount

The captured `$10,000,000+` selection is represented as:

```json
{
  "filter_state": {
    "mcdp": {
      "value": 10000000
    }
  }
}
```

The plus sign is not represented in the numeric value. The observed URL state stores `10000000`.

## 4. Important State Separation

The captured URLs also contain other filter-state keys.

In particular:

- `mcp` represents Monthly Payment state.
- `mcdp` represents Down Payment state.
- Other keys such as `price`, `doz`, and `sort` are outside this evidence scope.

The Down Payment fixtures intentionally isolate `mcdp`. They do not treat unrelated URL-state differences as Down Payment behavior.

## 5. Extraction Contract

The actual-output generator uses:

```python
filter.functions.url_state_adapter.extract_search_query_state
```

The extracted output is normalized to:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {}
}
```

For selected dollar amounts, `filter_state` contains only the observed `mcdp` object.

For No Down Payment, `filter_state` is empty because `mcdp` is absent.

The extractor does not infer a Down Payment value from Monthly Payment or listing-price state.

## 6. Validation

Run the scripts from the repository root.

### Create expected outputs

```powershell
python .\docs\sale\evidence\down-payment\create_expected_outputs.py
```

### Generate actual outputs

```powershell
python .\docs\sale\evidence\down-payment\generate_outputs.py
```

### Run fixture tests

```powershell
python -m pytest .\docs\sale\evidence\down-payment\test_fixture.py -v
```

Both generation scripts protect existing populated output files by default. Use `--overwrite` only when intentionally replacing existing outputs.

### Test result

**468 passed in 5.66s**

This is the locally reported result for the Down Payment fixture test run.

## 7. Scope and Limitations

This evidence establishes the observed URL-state representation of the Sale Down Payment filter.

It does not establish:

- The behavior of Monthly Payment (`mcp`).
- The behavior of listing-price filters.
- The behavior of other Sale filters.
- The effect of Down Payment selections on search results.
- Any undocumented backend interpretation of the selected amount.
- Behavior for selections not represented by captured evidence.

The captured HTML documents the available dropdown options. URL captures establish the selected filter's URL-state representation.

## 8. Conclusion

The Sale Down Payment filter uses:

```text
filterState.mcdp.value
```

for selected dollar amounts.

The value is numeric. When No Down Payment is selected, the `mcdp` key is absent.

The `$10,000,000+` boundary capture confirms that the highest available selection is represented by the numeric value `10000000`.

**Evidence status:** Fixture validation passed.