# Sale Credit Score Filter Evidence

**Evidence ID:** `G6-SALE-CREDIT-SCORE-1.0`  
**Version:** 1.0  
**Category:** Sale  
**Filter:** Credit Score  
**Zillow route:** `/homes/for_sale/`  
**Filter-state key:** `mccs`

## 1. Purpose

This evidence documents how Zillow represents the Sale Credit Score filter in its `searchQueryState` URL.

It records the observed mapping between the available Credit Score ranges and their corresponding `filterState.mccs` values.

## 2. Observed scenarios

| Scenario | Observed `mccs.value` |
|---|---|
| No selection | Key absent |
| 579 or below | `CS579_AND_BELOW` |
| 580–619 | `CS580_619` |
| 620–659 | `CS620_659` |
| 660–719 | `CS660_719` |
| 720 and above | `CS720_AND_ABOVE` |

## 3. URL-state structure

All six captured URLs use the Sale route:

`/homes/for_sale/`

When no Credit Score range is selected, `mccs` is absent from `filterState`.

When a range is selected, Zillow represents it as:

```json
{
  "mccs": {
    "value": "CS579_AND_BELOW"
  }
}
```

The `value` changes according to the selected range.

## 4. Expected normalized output

No selection:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {}
}
```

Selected range:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "mccs": {
      "value": "CS579_AND_BELOW"
    }
  }
}
```

The normalized output intentionally contains only the Credit Score filter state.

## 5. Unrelated state excluded

The captured URLs also contain unrelated state, including:

- `mcp`: Monthly Payment
- `sort`: Sorting preference

These values are not part of the Credit Score evidence and are excluded from the normalized output.

## 6. Evidence directory

```text
credit-score/
│   README.md
│   create_expected_outputs.py
│   generate_outputs.py
│   test_fixture.py
│
├── 579-or-below/
│   │   source_url.txt
│   │   expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── 580-619/
├── 620-659/
├── 660-719/
├── 720-and-above/
└── no-selection/
```

Each scenario directory contains:

- `source_url.txt` — captured Zillow URL.
- `expected_output.json` — independently defined expected normalized state.
- `fixture/actual_output.json` — output generated using the shared URL-state adapter.

## 7. Scripts

### Create expected outputs

```powershell
python .\create_expected_outputs.py
```

Use `--overwrite` only when intentionally replacing existing expected outputs.

### Generate actual outputs

```powershell
python .\generate_outputs.py
```

Use `--overwrite` only when intentionally replacing existing actual outputs.

### Run tests

```powershell
python -m pytest .\test_fixture.py -v
```

## 8. Validation results

**Latest reported result:**

```text
48 passed in 0.24s
```

The tests cover:

- Source URL existence.
- HTTPS Zillow host and Sale route.
- Credit Score state in captured URLs.
- Expected output existence and correctness.
- Actual output existence.
- Actual-to-expected JSON equality.
- Exclusion of unrelated filter state.

## 9. Scope and limitations

This evidence documents the six captured Credit Score scenarios only.

It establishes the observed URL-state representation. It does not establish:

- Whether Zillow returns properties for every range.
- Whether the filter behaves identically across all Zillow regions.
- Whether other property categories use the same representation.
- Whether the filter's internal behavior will remain unchanged in future Zillow releases.

**Status:** Evidence captured, normalized outputs generated, and fixture tests passing.