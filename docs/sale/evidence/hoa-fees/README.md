# Sale HOA Fees — URL-State Evidence

**Evidence ID:** G8-SALE-HOA-FEES-1.0  
**Category:** Sale  
**Filter:** Maximum HOA Fees  
**Route:** `/homes/for_sale/`  
**Scenarios:** 30  
**Validation:** 184 passed, 59 skipped, 0 failed

## 1. Purpose

This evidence set documents how Zillow serializes the Maximum HOA Fees filter into URL search state.

It covers:

- The default Any selection.
- No HOA Fee.
- Thirteen numeric maximum HOA fee selections.
- The effect of enabling the option to include homes with incomplete HOA data.
- Differences in the serialized `hoa` and `nohoa` keys between standard and incomplete-data scenarios.

The purpose is to establish observed URL-state behavior as a reference for the shared URL-state adapter and future application integration.

## 2. Evidence Scope

The evidence contains two independent groups of 15 scenarios each.

| Group | Scenarios | Description |
|---|---:|---|
| Standard | 15 | Maximum HOA fee selections under the standard data setting |
| Incomplete HOA data | 15 | The same selections with homes having incomplete HOA data included |
| **Total** | **30** | |

### 2.1 Scenario inventory

Both groups contain the following selections:

| Selection | Scenario directory |
|---|---|
| Any | `any/` |
| No HOA Fee | `no-hoa-fee/` |
| $50/month | `50/` |
| $100/month | `100/` |
| $200/month | `200/` |
| $300/month | `300/` |
| $400/month | `400/` |
| $500/month | `500/` |
| $600/month | `600/` |
| $700/month | `700/` |
| $800/month | `800/` |
| $900/month | `900/` |
| $1,000/month | `1000/` |
| $1,500/month | `1500/` |
| $2,000/month | `2000/` |

The second group places the same scenario directories under:

`incomplete-hoa-data/`

## 3. HTML Control Evidence

Two HTML snippets were examined:

- `docs/sale/html_snippets/hoa_fees.html`
- `docs/sale/html_snippets/incomplete_HOA_data.html`

Both snippets identify the following controls.

### 3.1 Maximum HOA fees dropdown

- Label: `Max HOA fees`
- Element ID: `hoa`
- Available options:
  - Any
  - No HOA Fee
  - $50/month
  - $100/month
  - $200/month
  - $300/month
  - $400/month
  - $500/month
  - $600/month
  - $700/month
  - $800/month
  - $900/month
  - $1000/month
  - $1500/month
  - $2000/month

The No HOA Fee option uses the HTML value `0`.

### 3.2 Incomplete HOA data checkbox

- Element ID: `includeHomesWithNoHoaData`
- Label: `Include homes with incomplete HOA data`
- Captured HTML state: checked

These are two separate UI controls. The dropdown represents the maximum HOA fee selection, while the checkbox controls whether homes with incomplete HOA data are included.

**Important:** The checked state in an HTML snippet documents the captured UI state. It does not independently establish the serialized URL behavior. The source URL captures are the authority for the observed URL-state mappings documented below.

## 4. Observed URL-State Behavior

All 30 source URLs use the Sale route:

`https://www.zillow.com/homes/for_sale/`

The normalized filter state contains only the HOA-specific keys:

- `hoa`
- `nohoa`

### 4.1 Standard group

| Selection | `hoa` | `nohoa` |
|---|---|---|
| Any | Absent | Absent |
| No HOA Fee | `{"max": 0}` | `{"value": false}` |
| Numeric maximum | `{"max": number}` | `{"value": false}` |

For numeric selections, `number` is the selected maximum fee.

Examples:

**$100/month**

```json
{
  "hoa": {
    "max": 100
  },
  "nohoa": {
    "value": false
  }
}
```

**$1,000/month**

```json
{
  "hoa": {
    "max": 1000
  },
  "nohoa": {
    "value": false
  }
}
```

**No HOA Fee**

```json
{
  "hoa": {
    "max": 0
  },
  "nohoa": {
    "value": false
  }
}
```

**Any**

```json
{}
```

### 4.2 Incomplete HOA-data group

| Selection | `hoa` | `nohoa` |
|---|---|---|
| Any | Absent | Absent |
| No HOA Fee | `{"max": 0}` | Absent |
| Numeric maximum | `{"max": number}` | Absent |

Examples:

**$100/month**

```json
{
  "hoa": {
    "max": 100
  }
}
```

**No HOA Fee**

```json
{
  "hoa": {
    "max": 0
  }
}
```

**Any**

```json
{}
```

The key difference is that the incomplete HOA-data group omits `nohoa` for selected fee values, whereas the standard group serializes `nohoa.value` as `false`.

## 5. Important Serialization Rules

### 5.1 Missing is not false

The following states are different and must remain distinguishable:

**Explicit false**

```json
{
  "nohoa": {
    "value": false
  }
}
```

**Absent key**

```json
{}
```

When `nohoa` is absent, the normalized output must not replace it with:

```json
{
  "nohoa": null
}
```

or:

```json
{
  "nohoa": {}
}
```

or:

```json
{
  "nohoa": {
    "value": false
  }
}
```

Those substitutions would change the observed URL-state representation.

### 5.2 Numeric zero is meaningful

The No HOA Fee selection is represented as:

```json
{
  "hoa": {
    "max": 0
  }
}
```

Zero must not be treated as a missing value or discarded through truthiness-based filtering.

### 5.3 Numeric values retain numeric types

The `hoa.max` field is a number, not a string.

Correct:

```json
{
  "hoa": {
    "max": 500
  }
}
```

Incorrect:

```json
{
  "hoa": {
    "max": "500"
  }
}
```

## 6. Fixture Structure

Each scenario contains its original source URL and independently authored expected output. Adapter-generated actual output is stored separately.

Representative structure:

```text
hoa-fees/
│
├── README.md
├── create_expected_outputs.py
├── generate_outputs.py
├── test_fixture.py
│
├── any/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── no-hoa-fee/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── 50/
│   ├── source_url.txt
│   ├── expected_output.json
│   └── fixture/
│       └── actual_output.json
│
├── .../
│
└── incomplete-hoa-data/
    ├── any/
    ├── no-hoa-fee/
    ├── 50/
    ├── .../
    └── 2000/
```

### 6.1 Source URL

`source_url.txt` stores the captured Zillow URL for an individual scenario.

The source URL is the input to the adapter.

### 6.2 Expected output

`expected_output.json` records the independently authored expected normalized state based on the observed URL behavior.

It is not generated by copying the adapter's output.

### 6.3 Actual output

`fixture/actual_output.json` records the normalized output extracted through the shared URL-state adapter.

Only the HOA-specific keys are retained in the normalized filter state.

The extraction preserves the distinction between absent keys and explicitly serialized values.

## 7. Normalized Output Schema

Each expected and actual output uses this structure:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {}
}
```

For a standard numeric fee selection:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "hoa": {
      "max": 500
    },
    "nohoa": {
      "value": false
    }
  }
}
```

For the equivalent incomplete-data scenario:

```json
{
  "route": "/homes/for_sale/",
  "filter_state": {
    "hoa": {
      "max": 500
    }
  }
}
```

Unrelated URL state, including sorting, map bounds, pagination, map visibility, list visibility, and search-term state, is outside this HOA-specific evidence scope.

## 8. Test Coverage

Automated validation is implemented in `test_fixture.py`.

The tests cover:

1. Expected scenario count.
2. Valid Zillow Sale source URLs.
3. Expected output schema.
4. Actual output schema.
5. Actual output matching expected output.
6. Actual output matching the shared adapter's HOA state.
7. Fifteen scenarios in each group.
8. Any selection having no HOA-specific keys.
9. Incomplete-data scenarios omitting `nohoa`.
10. Standard fee scenarios explicitly including `nohoa.value = false`.

### 8.1 Test execution

Run from:

`C:\upwork\zillow\docs\sale\evidence\hoa-fees`

Command:

```powershell
python -m pytest .\test_fixture.py -v
```

### 8.2 Verified result

```text
184 passed, 59 skipped in 2.84s
```

| Result | Count |
|---|---:|
| Passed | 184 |
| Skipped | 59 |
| Failed | 0 |
| **Total** | **243** |

The skipped tests are conditional scenario checks that do not apply to every parameterized scenario.

The test suite completed successfully with no failures.

## 9. Adapter Integration Boundary

This evidence validates the behavior exposed by the shared URL-state adapter:

`filter/functions/url_state_adapter.py`

The evidence does not authorize changes to the protected application integration files.

The purpose is to preserve verified URL behavior before implementing or changing application-level filter handling.

## 10. Conclusions

The captured Sale HOA Fees URLs establish the following behavior:

1. Any selection does not serialize either `hoa` or `nohoa`.
2. No HOA Fee serializes `hoa.max = 0`.
3. Numeric maximum selections serialize the selected number under `hoa.max`.
4. Standard scenarios serialize `nohoa.value = false` whenever a fee selection is active.
5. Incomplete HOA-data scenarios omit `nohoa` entirely, including when a fee selection is active.
6. The absent `nohoa` key is semantically distinct from an explicitly serialized false value.
7. All 30 scenarios have matching expected and adapter-generated actual outputs.
8. Automated fixture validation completed with 184 passing tests, 59 conditional skips, and zero failures.

**Evidence status: Validated.**

This README documents observed URL-state behavior. It does not claim that the application UI or production scraping workflow has been integrated or validated by this evidence set.